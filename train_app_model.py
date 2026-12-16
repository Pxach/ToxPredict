"""Train the bedside models used by the web app and write them to webapp/model/.

The research notebooks use 71 features, some of which a physician does not have at the bedside.
This script trains on what the app's form collects:
    up to 3 symptoms (the first one flagged as the first observed), age, sex, region,
    plus two optional fields: route of exposure and circumstance.
The season is filled in automatically from today's date.

Two LightGBM models are trained with the tuned settings from LightGBM_Model.ipynb
(lgbm_best_params_{type,substance}.json): one for the poisoning category, one for the substance.

Because route and circumstance are optional in the form, a random 25 % of training rows have them
hidden, so the model also learns to predict when they are unknown.

Confidence rule (same method as Confidence_TopK_Category.ipynb / Confidence_TopK_Substance.ipynb):
out-of-fold probabilities on the training data -> one temperature (calibration) -> two thresholds,
so each prediction falls in one tier:
    confident  calibrated top-1 probability >= t_confident        -> one answer
    shortlist  otherwise, top-3 probability mass >= t_shortlist   -> top 3 + "uncertain" flag
    low        otherwise                                          -> no guess, "low confidence" flag
The rule is fitted on the app's own models (bedside features), not copied from the notebooks, whose
models use more features. The test set is only used to report how the tiers perform.

Output (no pickle, so loading the model cannot run code):
    model/type_model.txt, model/substance_model.txt   LightGBM text models
    model/manifest.json                                features, category levels, classes, metrics,
                                                       confidence rules, checksums

Usage:
    python train_app_model.py            # train on 80 %, evaluate on the held-out 20 %
    python train_app_model.py --full     # same evaluation, then refit on 100 % of the data for deployment
                                         # (the confidence rule is re-fitted the same way on 100 %)
"""
import lightgbm as lgb  # imported first: avoids a DLL clash with pandas/sklearn on some Windows setups

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.special import log_softmax, softmax
from sklearn.metrics import accuracy_score, f1_score, top_k_accuracy_score
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.utils.class_weight import compute_sample_weight

from app.features import age_group

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
OUT = HERE / "model"
SEED, TEST_SIZE, MASK_P = 42, 0.20, 0.25

NUMERIC = ["age", "age_missing", "n_symptoms", "no_symptom_documented"]
CATEGORICAL = ["Age_INTOX", "Sexe", "Saison", "Region", "sym_first", "Circonstance_2", "Voie_1"]
OPTIONAL = ["Circonstance_2", "Voie_1"]

DEFAULT_PARAMS = {  # used only if the tuned-params file is missing
    "type": {"learning_rate": 0.03, "num_leaves": 63, "min_child_samples": 10, "subsample": 0.8,
             "colsample_bytree": 0.6, "reg_lambda": 0.1, "balance": "sqrt"},
    "substance": {"learning_rate": 0.03, "num_leaves": 31, "min_child_samples": 5, "subsample": 0.9,
                  "colsample_bytree": 0.35, "reg_lambda": 0.3, "balance": "none"},
}
DEFAULT_TREES = {"type": 250, "substance": 200}

# Confidence rule: folds and accuracy targets as in Confidence_TopK_{Category,Substance}.ipynb
CONFIDENCE = {
    "type":      {"folds": 5, "target_confident": 0.85, "target_shortlist": 0.90},
    "substance": {"folds": 3, "target_confident": 0.80, "target_shortlist": 0.70},
}
SHORTLIST_K = 3
MIN_CASES = 100      # a threshold must keep at least this many out-of-fold cases


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_params(target):
    f = PROJECT / f"lgbm_best_params_{target}.json"
    if f.exists():
        j = json.loads(f.read_text(encoding="utf-8"))
        return dict(j["best_params"]), int(j["n_estimators"]), f.name
    return dict(DEFAULT_PARAMS[target]), DEFAULT_TREES[target], "defaults"


def sample_weight(y, mode):
    if mode in (None, "none"):
        return None
    w = compute_sample_weight("balanced", y)
    return np.sqrt(w) if mode == "sqrt" else w


def to_frame(X, features, cats):
    X = X[features].copy()
    for c in CATEGORICAL:
        X[c] = pd.Categorical(X[c].astype("string"), categories=cats[c])
    for c in NUMERIC + [f for f in features if f.startswith("sym_") and f != "sym_first"]:
        X[c] = X[c].astype(float)
    return X


def mask_optional(X, rng):
    X = X.copy()
    for c in OPTIONAL:
        X.loc[rng.random(len(X)) < MASK_P, c] = np.nan
    return X


def train(X, y, n_classes, params, n_trees):
    p = dict(params)
    balance = p.pop("balance", "none")
    clf = lgb.LGBMClassifier(objective="multiclass", n_estimators=n_trees, subsample_freq=1,
                             random_state=SEED, n_jobs=-1, verbose=-1, **p)
    clf.fit(X, y, sample_weight=sample_weight(y, balance))
    assert list(clf.classes_) == list(range(n_classes)), "every class must appear in the training data"
    return clf


# ---------------------------------------------------------------- confidence rule
def fit_fold(X, y, params, n_trees):
    """Like train(), but a fold may miss a very rare class, so no check on the class list."""
    p = dict(params)
    balance = p.pop("balance", "none")
    clf = lgb.LGBMClassifier(objective="multiclass", n_estimators=n_trees, subsample_freq=1,
                             random_state=SEED, n_jobs=-1, verbose=-1, **p)
    return clf.fit(X, y, sample_weight=sample_weight(y, balance))


def oof_proba(X, y, n_classes, params, n_trees, folds):
    P = np.zeros((len(X), n_classes))
    for tr, va in StratifiedKFold(n_splits=folds, shuffle=True, random_state=SEED).split(X, y):
        m = fit_fold(X.iloc[tr], y[tr], params, n_trees)
        P[np.ix_(va, m.classes_)] = m.predict_proba(X.iloc[va])
    return P


def _logp(P):
    return np.log(np.clip(P, 1e-12, 1))


def calibrate(P, T):
    return softmax(_logp(P) / T, axis=1)


def fit_temperature(P, y):
    nll = lambda lt: -log_softmax(_logp(P) / np.exp(lt), axis=1)[np.arange(len(y)), y].mean()
    return float(np.exp(minimize_scalar(nll, bounds=(-3, 3), method="bounded").x))


def topk_hits(P, y, k):
    return (np.argsort(-P, axis=1)[:, :k] == y[:, None]).any(1)


def topk_mass(P, k):
    return -np.sort(-P, axis=1)[:, :k].sum(1)


def choose_threshold(conf, hit, target):
    """Lowest threshold whose selected cases still reach the target accuracy (largest coverage)."""
    o = np.argsort(-conf, kind="stable")
    n = np.arange(1, len(o) + 1)
    acc = np.cumsum(hit[o]) / n
    ok = np.where((acc >= target) & (n >= MIN_CASES))[0]
    return float(conf[o][ok.max()]) if len(ok) else float("inf")


def fit_rule(P, y, target_conf, target_short):
    t1 = choose_threshold(P.max(1), topk_hits(P, y, 1), target_conf)
    rest = P.max(1) < t1
    t3 = choose_threshold(topk_mass(P[rest], SHORTLIST_K), topk_hits(P[rest], y[rest], SHORTLIST_K), target_short)
    return t1, t3


def tiers(P, t1, t3):
    return np.where(P.max(1) >= t1, "confident", np.where(topk_mass(P, SHORTLIST_K) >= t3, "shortlist", "low"))


def tier_report(P, y, t1, t3):
    tr = tiers(P, t1, t3)
    h1, h3 = topk_hits(P, y, 1), topk_hits(P, y, SHORTLIST_K)
    out = {}
    for t in ("confident", "shortlist", "low"):
        m = tr == t
        out[t] = {"share": round(float(m.mean()), 4),
                  "top1": round(float(h1[m].mean()), 4) if m.any() else None,
                  "top3": round(float(h3[m].mean()), 4) if m.any() else None}
    out["confident_and_wrong"] = round(float(((tr == "confident") & ~h1).mean()), 4)
    return out


def confidence_rule(X, y, n_classes, params, n_trees, target):
    """Temperature + thresholds from out-of-fold probabilities on (X, y)."""
    c = CONFIDENCE[target]
    P = oof_proba(X, y, n_classes, params, n_trees, c["folds"])
    T = fit_temperature(P, y)
    Pc = calibrate(P, T)
    t1, t3 = fit_rule(Pc, y, c["target_confident"], c["target_shortlist"])
    return {"temperature": round(T, 6), "t_confident": round(t1, 6), "t_shortlist": round(t3, 6),
            "shortlist_k": SHORTLIST_K, "target_confident": c["target_confident"],
            "target_shortlist": c["target_shortlist"],
            "chosen_on": f"out-of-fold predictions, {c['folds']} folds, seed {SEED}, {len(y)} cases",
            "oof": tier_report(Pc, y, t1, t3)}


def evaluate(clf, X, y, n_classes, k):
    P = clf.predict_proba(X)
    pred = P.argmax(1)
    labels = np.arange(n_classes)
    return {
        "accuracy": round(accuracy_score(y, pred), 4),
        "f1_weighted": round(f1_score(y, pred, average="weighted", zero_division=0), 4),
        "top3": round(top_k_accuracy_score(y, P, k=3, labels=labels), 4),
        **({"top5": round(top_k_accuracy_score(y, P, k=5, labels=labels), 4)} if k >= 5 else {}),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true", help="refit on 100%% of the data after evaluating")
    args = ap.parse_args()

    cfg = json.loads((PROJECT / "feature_config.json").read_text(encoding="utf-8"))
    data = pd.read_csv(PROJECT / "data_toxique_clean.csv", low_memory=False)

    sym_cols = [c for c in cfg["binary"] if c.startswith("sym_")]
    assert len(sym_cols) == len(cfg["kept_symptoms"])
    symptom_columns = dict(zip(cfg["kept_symptoms"], sym_cols))
    features = NUMERIC + sym_cols + CATEGORICAL

    # derive the age group from age exactly as the app does (kept from the registry when age is missing)
    has_age = data["age"].notna()
    data.loc[has_age, "Age_INTOX"] = data.loc[has_age, "age"].map(age_group)

    # substance -> its most frequent category, so the app can show which category each substance belongs to
    sub2type = (data.groupby("target_substance")["target_type"]
                .agg(lambda s: s.value_counts().index[0]).to_dict())

    # one split for both targets, stratified on the finer one is impossible for rare classes,
    # so stratify on substance (77 classes) which also keeps the category mix
    idx_tr, idx_te = train_test_split(np.arange(len(data)), test_size=TEST_SIZE, random_state=SEED,
                                      stratify=data["target_substance"])
    tr, te = data.iloc[idx_tr], data.iloc[idx_te]
    cats = {c: sorted(tr[c].dropna().astype(str).unique().tolist()) for c in CATEGORICAL}

    rng = np.random.default_rng(SEED)
    X_tr = to_frame(mask_optional(tr, rng), features, cats)
    X_te = to_frame(te, features, cats)
    X_te_unknown = to_frame(te.assign(**{c: np.nan for c in OPTIONAL}), features, cats)

    OUT.mkdir(exist_ok=True)
    manifest = {
        "version": datetime.now(timezone.utc).strftime("%Y%m%d-%H%M"),
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "trained_on": "100% of data (--full)" if args.full else f"{int((1 - TEST_SIZE) * 100)}% split",
        "n_cases": int(len(data)),
        "features": features,
        "categorical": CATEGORICAL,
        "categories": cats,
        "symptom_columns": symptom_columns,
        "symptom_frequency": {s: int(data[c].sum()) for s, c in symptom_columns.items()},
        "substance_to_type": sub2type,
        "optional_mask_rate": MASK_P,
        "models": {},
    }

    for target, col, k in [("type", "target_type", 3), ("substance", "target_substance", 5)]:
        le = LabelEncoder().fit(data[col])
        n = len(le.classes_)
        y_tr, y_te = le.transform(tr[col]), le.transform(te[col])
        params, n_trees, src = load_params(target)

        print(f"[{target}] {n} classes, {n_trees} trees, params from {src} ...", flush=True)
        clf = train(X_tr, y_tr, n, params, n_trees)
        m_known = evaluate(clf, X_te, y_te, n, k)
        m_unknown = evaluate(clf, X_te_unknown, y_te, n, k)
        print(f"   test, route+circumstance known:   {m_known}")
        print(f"   test, route+circumstance unknown: {m_unknown}")

        # confidence rule chosen on out-of-fold training predictions, then reported once on the test set
        rule = confidence_rule(X_tr, y_tr, n, params, n_trees, target)
        T, t1, t3 = rule["temperature"], rule["t_confident"], rule["t_shortlist"]
        rule["test"] = {
            "fields_known": tier_report(calibrate(clf.predict_proba(X_te), T), y_te, t1, t3),
            "route_circumstance_unknown": tier_report(calibrate(clf.predict_proba(X_te_unknown), T), y_te, t1, t3),
        }
        print(f"   confidence rule: T={T:.3f} t_confident={t1:.3f} t_shortlist={t3:.3f}")
        print(f"   test tiers, fields known:   {rule['test']['fields_known']}")
        print(f"   test tiers, fields unknown: {rule['test']['route_circumstance_unknown']}")

        if args.full:
            X_all = to_frame(mask_optional(data, rng), features, cats)
            y_all = le.transform(data[col])
            clf = train(X_all, y_all, n, params, n_trees)
            # same procedure on 100 %; the test figures above stay the honest estimate of how the tiers perform
            full_rule = confidence_rule(X_all, y_all, n, params, n_trees, target)
            full_rule["test"] = rule["test"]
            full_rule["test_note"] = ("test figures come from the 80/20 evaluation run, "
                                      "with a rule fitted the same way on the 80 % training part")
            rule = full_rule
            print(f"   deployed rule (100 %): T={rule['temperature']:.3f} "
                  f"t_confident={rule['t_confident']:.3f} t_shortlist={rule['t_shortlist']:.3f}")

        path = OUT / f"{target}_model.txt"
        clf.booster_.save_model(str(path))
        manifest["models"][target] = {
            "file": path.name,
            "sha256": sha256(path),
            "classes": le.classes_.tolist(),
            "n_trees": n_trees,
            "params_source": src,
            "test_metrics": {"fields_known": m_known, "route_circumstance_unknown": m_unknown},
            "confidence": rule,
        }

    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved model version {manifest['version']} to {OUT}")


if __name__ == "__main__":
    main()
