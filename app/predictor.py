"""Loads the bedside models and turns a patient entry into predictions and explanations.

To plug in an improved model later, retrain with `train_app_model.py` (or write the same
manifest + LightGBM text files yourself). Nothing else in the app needs to change.
"""
import lightgbm as lgb  # keep first: avoids a DLL clash with pandas on some Windows setups

import hashlib
import json
import logging
import threading
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from . import labels
from .features import build_row
from .schemas import PatientIn

log = logging.getLogger("toxapp.model")

TOP_CATEGORIES = 5
TOP_SUBSTANCES = 5


class ModelUnavailable(Exception):
    pass


class UnknownClass(Exception):
    pass


class Predictor:
    def __init__(self):
        self.ready = False
        self.version = None
        self.error = None
        self._lock = threading.Lock()

    # ------------------------------------------------------------ loading
    def load(self, model_dir: Path):
        try:
            manifest = json.loads((model_dir / "manifest.json").read_text(encoding="utf-8"))
            boosters = {}
            for target, info in manifest["models"].items():
                path = model_dir / info["file"]
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                if digest != info["sha256"]:
                    raise ValueError(f"checksum mismatch for {info['file']}; the model file was modified")
                boosters[target] = lgb.Booster(model_file=str(path))
                if "confidence" not in info:
                    raise ValueError(f"no confidence rule for '{target}'; retrain with train_app_model.py")
            self.m = manifest
            self.rules = {t: info["confidence"] for t, info in manifest["models"].items()}
            self.boosters = boosters
            self.classes = {t: info["classes"] for t, info in manifest["models"].items()}
            self.features = manifest["features"]
            self.symptom_columns = manifest["symptom_columns"]
            self.column_to_symptom = {v: k for k, v in self.symptom_columns.items()}
            self.version = manifest["version"]
            self.ready, self.error = True, None
            log.info("model %s loaded from %s", self.version, model_dir)
        except Exception as e:  # app still starts; predictions return 503 until a valid model is present
            self.ready, self.error = False, str(e)
            log.error("model not loaded: %s", e)

    def _check(self):
        if not self.ready:
            raise ModelUnavailable()

    # ------------------------------------------------------------ features
    def frame(self, p: PatientIn, today) -> tuple[pd.DataFrame, dict]:
        row = build_row(symptoms=p.symptoms, age=p.age_years, sex=p.sex, region=p.region, route=p.route,
                        circumstance=p.circumstance, today=today, symptom_columns=self.symptom_columns)
        X = pd.DataFrame([row])[self.features]
        for c in self.m["categorical"]:
            X[c] = pd.Categorical(X[c].astype("string"), categories=self.m["categories"][c])
        num = [f for f in self.features if f not in self.m["categorical"]]
        X[num] = X[num].astype(float)
        return X, row

    def _proba(self, target, X):
        """Calibrated probabilities: the model's output, temperature-scaled as fitted at training time.
        The ranking is unchanged; only the probability values move."""
        with self._lock:
            p = self.boosters[target].predict(X, num_threads=1)[0]
        z = np.log(np.clip(p, 1e-12, 1)) / self.rules[target]["temperature"]
        z = np.exp(z - z.max())
        return z / z.sum()

    def _tier(self, target, p) -> dict:
        """Confidence tier from the rule fitted on out-of-fold training predictions."""
        r = self.rules[target]
        top = np.sort(p)[::-1]
        top1, mass = float(top[0]), float(top[:r["shortlist_k"]].sum())
        tier = "confident" if top1 >= r["t_confident"] else "shortlist" if mass >= r["t_shortlist"] else "low"
        return {"tier": tier, "top1": round(top1, 4), "top3_mass": round(mass, 4)}

    def _contrib(self, target, X):
        with self._lock:
            c = self.boosters[target].predict(X, pred_contrib=True, num_threads=1)[0]
        return c.reshape(len(self.classes[target]), len(self.features) + 1)  # last column = bias

    # ------------------------------------------------------------ labels
    @staticmethod
    def _category(code, p=None):
        fr, en = labels.pair(labels.CATEGORIES, code)
        out = {"code": code, "label_fr": fr, "label_en": en}
        if p is not None:
            out["probability"] = round(float(p), 4)
        return out

    def _substance(self, code, p=None):
        cat = self.m["substance_to_type"].get(code, "")
        fr, en = labels.substance_label(code, cat)
        out = {"code": code, "label_fr": fr, "label_en": en, "category": self._category(cat)}
        if p is not None:
            out["probability"] = round(float(p), 4)
        return out

    # ------------------------------------------------------------ predict
    def predict(self, p: PatientIn, today) -> dict:
        self._check()
        X, row = self.frame(p, today)
        pt = self._proba("type", X)
        ps = self._proba("substance", X)
        ct, cs = self.classes["type"], self.classes["substance"]

        top_t = np.argsort(pt)[::-1][:TOP_CATEGORIES]
        top_s = np.argsort(ps)[::-1][:TOP_SUBSTANCES]
        confidence = {"type": self._tier("type", pt), "substance": self._tier("substance", ps)}

        notes = []
        if not p.symptoms:
            notes.append("no_symptoms")
        if p.route is None or p.circumstance is None:
            notes.append("optional_missing")
        if p.age_years is None:
            notes.append("age_missing")

        return {
            "model_version": self.version,
            "categories": [self._category(ct[i], pt[i]) for i in top_t],
            "substances": [self._substance(cs[i], ps[i]) for i in top_s],
            "substances_top5_mass": round(float(ps[top_s].sum()), 4),
            "confidence": confidence,
            "notes": notes,
            "derived": {
                "season": row["Saison"],
                "season_fr": labels.pair(labels.SEASONS, row["Saison"])[0],
                "season_en": labels.pair(labels.SEASONS, row["Saison"])[1],
                "age_group": None if p.age_years is None else row["Age_INTOX"],
                "age_group_fr": None if p.age_years is None else labels.pair(labels.AGE_GROUPS, row["Age_INTOX"])[0],
                "age_group_en": None if p.age_years is None else labels.pair(labels.AGE_GROUPS, row["Age_INTOX"])[1],
            },
        }

    # ------------------------------------------------------------ explain
    def explain(self, p: PatientIn, target: str, class_code: str | None, today) -> dict:
        """Per-factor contributions (SHAP values computed by LightGBM) for one class, grouped so that
        each factor corresponds to something the physician entered."""
        self._check()
        X, row = self.frame(p, today)
        classes = self.classes[target]
        proba = self._proba(target, X)
        if class_code is None:
            k = int(np.argmax(proba))
        elif class_code in classes:
            k = classes.index(class_code)
        else:
            raise UnknownClass()
        c = dict(zip(self.features, self._contrib(target, X)[k][:-1]))

        factors = []

        def add(key, value, label_fr, label_en, kind, detail_fr="", detail_en=""):
            factors.append({"key": key, "kind": kind, "contribution": round(float(value), 4),
                            "label_fr": label_fr, "label_en": label_en,
                            "detail_fr": detail_fr, "detail_en": detail_en})

        entered = set(p.symptoms)
        for i, s in enumerate(p.symptoms):
            col = self.symptom_columns[s]
            v = c[col] + (c["sym_first"] if i == 0 else 0.0)
            fr, en = labels.pair(labels.SYMPTOMS, s)
            add(f"symptom:{s}", v, fr, en, "symptom",
                "premier symptôme" if i == 0 else "", "first symptom" if i == 0 else "")

        absent = sum(c[col] for s, col in self.symptom_columns.items() if s not in entered)
        if not p.symptoms:
            absent += c["sym_first"]
        add("absent_symptoms", absent, "Symptômes non signalés", "Symptoms not reported", "absent",
            "absence des autres signes", "absence of the other signs")

        add("n_symptoms", c["n_symptoms"] + c["no_symptom_documented"],
            "Nombre de symptômes", "Number of symptoms", "context", str(len(p.symptoms)), str(len(p.symptoms)))

        age_v = c["age"] + c["age_missing"] + c["Age_INTOX"]
        if p.age_years is None:
            add("age", age_v, "Âge", "Age", "patient", "inconnu", "unknown")
        else:
            a = p.age_years
            a_fr = f"{a:g} ans" if a >= 1 else f"{round(a * 12):g} mois"
            a_en = f"{a:g} years" if a >= 1 else f"{round(a * 12):g} months"
            add("age", age_v, "Âge", "Age", "patient", a_fr, a_en)

        for key, col, table, fr, en, kind in [
            ("sex", "Sexe", labels.SEXES, "Sexe", "Sex", "patient"),
            ("region", "Region", labels.REGIONS, "Région", "Region", "patient"),
            ("route", "Voie_1", labels.ROUTES, "Voie d'exposition", "Route of exposure", "exposure"),
            ("circumstance", "Circonstance_2", labels.CIRCUMSTANCES, "Circonstance", "Circumstance", "exposure"),
            ("season", "Saison", labels.SEASONS, "Saison", "Season", "context"),
        ]:
            val = row[col]
            if isinstance(val, str):
                d_fr, d_en = labels.pair(table, val)
            else:
                d_fr, d_en = "inconnu(e)", "unknown"
            add(key, c[col], fr, en, kind, d_fr, d_en)

        factors.sort(key=lambda f: abs(f["contribution"]), reverse=True)
        cls = self._category(classes[k]) if target == "type" else self._substance(classes[k])
        return {
            "model_version": self.version,
            "target": target,
            "class": {**cls, "probability": round(float(proba[k]), 4)},
            "factors": factors,
            "units": "log-odds contribution (SHAP) to this class's score; positive = supports it",
        }

    # ------------------------------------------------------------ options for the form
    def options(self) -> dict:
        self._check()
        freq = self.m["symptom_frequency"]
        symptoms = sorted(self.symptom_columns, key=lambda s: -freq.get(s, 0))
        tm = self.m["models"]
        return {
            "model": {
                "version": self.version,
                "created_utc": self.m["created_utc"],
                "trained_on": self.m["trained_on"],
                "n_cases": self.m["n_cases"],
                "metrics": {t: tm[t]["test_metrics"] for t in tm},
                "confidence": {t: {"shortlist_k": tm[t]["confidence"]["shortlist_k"],
                                   "test": tm[t]["confidence"]["test"]} for t in tm},
                "n_categories": len(self.classes["type"]),
                "n_substances": len(self.classes["substance"]),
            },
            "symptoms": [{"code": s, "label_fr": labels.pair(labels.SYMPTOMS, s)[0],
                          "label_en": labels.pair(labels.SYMPTOMS, s)[1], "cases": freq.get(s, 0)}
                         for s in symptoms],
            "regions": [{"code": k, "label": v[0], "cities": v[1]} for k, v in labels.REGIONS.items()],
            "sexes": [{"code": k, "label_fr": v[0], "label_en": v[1]} for k, v in labels.SEXES.items()],
            "routes": [{"code": k, "label_fr": v[0], "label_en": v[1]} for k, v in labels.ROUTES.items()],
            "circumstances": [{"code": k, "label_fr": v[0], "label_en": v[1]}
                              for k, v in labels.CIRCUMSTANCES.items()],
        }


predictor = Predictor()


def today_in(tz_name: str):
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo(tz_name)).date()
    except Exception:  # tz database not installed (common on Windows without the tzdata package)
        return datetime.now().date()
