"""End-to-end API tests against a real server process with a throw-away database.

    python tests/test_api.py          (or: pytest tests/)
"""
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_server():
    tmp = tempfile.mkdtemp()
    env = {**os.environ, "TOX_DB_PATH": str(Path(tmp) / "test.db"), "TOX_COOKIE_SECURE": "false",
           "TOX_ENV": "production", "TOX_ALLOWED_HOSTS": "127.0.0.1", "PYTHONIOENCODING": "utf-8",
           "TOX_LOGIN_MAX_FAILURES": "3"}
    out = subprocess.run([sys.executable, "manage.py", "create-user", "dr.test", "--name", "Dr Test"],
                         cwd=ROOT, env=env, capture_output=True, text=True, check=True).stdout
    temp_pw = re.search(r"Temporary password: (\S+)", out).group(1)
    subprocess.run([sys.executable, "manage.py", "create-user", "dr.lock"], cwd=ROOT, env=env,
                   capture_output=True, check=True)
    port = free_port()
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1",
                             "--port", str(port), "--log-level", "warning"], cwd=ROOT, env=env)
    base = f"http://127.0.0.1:{port}"
    for _ in range(120):
        try:
            if httpx.get(f"{base}/api/health").json()["model_loaded"]:
                break
        except Exception:
            pass
        time.sleep(0.5)
    else:
        proc.kill()
        raise RuntimeError("server did not start")
    return proc, base, temp_pw


PATIENT = {"symptoms": ["vomissements", "douleurs digestives", "somnolence"], "age_years": 24,
           "sex": "feminin", "region": "fes-boulemane", "route": "orale", "circumstance": "suicidaire"}


def run():
    proc, base, temp_pw = start_server()
    passed = 0

    def check(name, cond):
        nonlocal passed
        assert cond, name
        passed += 1
        print(f"  ok  {name}")

    try:
        c = httpx.Client(base_url=base)
        r = c.get("/")
        check("index served with CSP", r.status_code == 200 and "script-src 'self'" in r.headers["content-security-policy"])
        check("frame + sniffing headers", r.headers["x-frame-options"] == "DENY" and r.headers["x-content-type-options"] == "nosniff")
        check("API docs disabled in production", c.get("/api/docs").status_code == 404)
        check("unknown host rejected", httpx.get(f"{base}/api/health", headers={"Host": "evil.example"}).status_code == 400)

        check("options need sign-in", c.get("/api/options").status_code == 401)
        check("predict needs sign-in", c.post("/api/predict", json=PATIENT).status_code == 401)

        r1 = c.post("/api/auth/login", json={"username": "dr.test", "password": "wrong-password"})
        r2 = c.post("/api/auth/login", json={"username": "nobody", "password": "wrong-password"})
        check("wrong password and unknown user look the same",
              r1.status_code == r2.status_code == 401 and r1.json() == r2.json())

        r = c.post("/api/auth/login", json={"username": "dr.test", "password": temp_pw})
        check("login with temporary password", r.status_code == 200 and r.json()["must_change_password"])
        cookie = r.headers["set-cookie"].lower()
        check("session cookie is HttpOnly + SameSite=Strict", "httponly" in cookie and "samesite=strict" in cookie)
        csrf = r.json()["csrf_token"]
        check("temporary password blocks predictions",
              c.get("/api/options").json()["error"]["code"] == "password_change_required")

        r = c.post("/api/auth/change-password", json={"current_password": temp_pw, "new_password": "short"})
        check("missing CSRF token rejected", r.status_code == 403 and r.json()["error"]["code"] == "csrf_failed")
        H = {"X-CSRF-Token": csrf}
        r = c.post("/api/auth/change-password", json={"current_password": temp_pw, "new_password": "short"}, headers=H)
        check("weak password rejected", r.status_code == 422 and r.json()["error"]["code"] == "weak_password")
        r = c.post("/api/auth/change-password",
                   json={"current_password": temp_pw, "new_password": "correct horse battery staple"}, headers=H)
        check("password changed", r.status_code == 200)

        o = c.get("/api/options").json()
        check("options list 59 symptoms and 16 regions", len(o["symptoms"]) == 59 and len(o["regions"]) == 16)

        check("predict without CSRF rejected", c.post("/api/predict", json=PATIENT).status_code == 403)
        r = c.post("/api/predict", json=PATIENT, headers=H)
        p = r.json()
        check("predict returns 5 categories and 5 substances",
              r.status_code == 200 and len(p["categories"]) == 5 and len(p["substances"]) == 5)
        probs = [x["probability"] for x in p["categories"]]
        check("category probabilities sorted and <= 1", probs == sorted(probs, reverse=True) and sum(probs) <= 1.0001)
        print(f"      -> {p['categories'][0]['label_en']} {probs[0]:.0%} ({p['confidence']['type']['tier']}), "
              f"{p['substances'][0]['label_fr']} {p['substances'][0]['probability']:.0%} "
              f"({p['confidence']['substance']['tier']})")
        conf = p["confidence"]
        check("a confidence tier for category and substance",
              all(conf[t]["tier"] in {"confident", "shortlist", "low"} for t in ("type", "substance")))
        check("tier inputs match the listed probabilities",
              abs(conf["type"]["top1"] - probs[0]) < 1e-3
              and abs(conf["type"]["top3_mass"] - sum(probs[:3])) < 2e-3)
        mc = o["model"]["confidence"]
        check("options carry the tiers' test results",
              all(set(mc[t]["test"]["fields_known"]) >= {"confident", "shortlist", "low"} for t in ("type", "substance")))
        check("no-store on API responses", r.headers["cache-control"] == "no-store")

        r = c.post("/api/predict", json={**PATIENT, "route": None, "circumstance": None, "age_years": None,
                                         "sex": None, "region": None}, headers=H)
        check("unknown optional fields accepted and flagged",
              r.status_code == 200 and {"optional_missing", "age_missing"} <= set(r.json()["notes"]))
        r = c.post("/api/predict", json={"symptoms": [], "age_years": 3, "sex": "masculin"}, headers=H)
        check("no symptoms accepted and flagged", r.status_code == 200 and "no_symptoms" in r.json()["notes"])

        bad = [
            ("unknown symptom", {**PATIENT, "symptoms": ["telepathy"]}),
            ("too many symptoms", {**PATIENT, "symptoms": ["coma", "myosis", "sueurs", "apnee"]}),
            ("duplicate symptom", {**PATIENT, "symptoms": ["coma", "coma"]}),
            ("age out of range", {**PATIENT, "age_years": 200}),
            ("unknown region", {**PATIENT, "region": "atlantis"}),
            ("unknown sex value", {**PATIENT, "sex": "x"}),
            ("extra field", {**PATIENT, "name": "Patient Name"}),
        ]
        for name, body in bad:
            r = c.post("/api/predict", json=body, headers=H)
            check(f"rejects {name}", r.status_code == 422 and r.json()["error"]["code"] == "invalid_input"
                  and "Patient Name" not in r.text)

        r = c.post("/api/predict", content=b"x" * 40_000, headers={**H, "Content-Type": "application/json"})
        check("oversized body rejected", r.status_code == 413)
        r = c.post("/api/predict", content=b"{not json", headers={**H, "Content-Type": "application/json"})
        check("malformed JSON rejected", r.status_code == 422)

        r = c.post("/api/explain", json=PATIENT, headers=H)
        e = r.json()
        check("explain top category", r.status_code == 200 and e["class"]["code"] == p["categories"][0]["code"])
        keys = {f["key"] for f in e["factors"]}
        check("explanation has one factor per entered item",
              {"symptom:vomissements", "symptom:douleurs digestives", "symptom:somnolence", "age", "sex",
               "region", "route", "circumstance", "season"} <= keys)
        sub = p["substances"][1]["code"]
        r = c.post("/api/explain", json={**PATIENT, "target": "substance", "class_code": sub}, headers=H)
        check("explain a chosen substance", r.status_code == 200 and r.json()["class"]["code"] == sub)
        r = c.post("/api/explain", json={**PATIENT, "target": "substance", "class_code": "unicorn"}, headers=H)
        check("explain unknown class rejected", r.status_code == 422)

        # lockout after repeated failures (limit set to 3 for this test)
        lc = httpx.Client(base_url=base)
        for _ in range(3):
            lc.post("/api/auth/login", json={"username": "dr.lock", "password": "nope-nope-nope"})
        r = lc.post("/api/auth/login", json={"username": "dr.lock", "password": "nope-nope-nope"})
        check("locked account still answers 'invalid credentials' to a wrong password", r.status_code == 401)

        r = c.post("/api/auth/logout", headers=H)
        check("logout", r.status_code == 200)
        check("session gone after logout", c.get("/api/auth/me").status_code == 401)
        c.cookies.clear()
        r = c.post("/api/auth/login", json={"username": "dr.test", "password": "correct horse battery staple"})
        check("login with new password", r.status_code == 200 and not r.json()["must_change_password"])

        print(f"\nAll {passed} checks passed.")
    finally:
        proc.terminate()
        proc.wait(10)


def test_api():  # pytest entry point
    run()


if __name__ == "__main__":
    run()
