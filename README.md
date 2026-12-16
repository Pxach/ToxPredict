# ToxPredict

ToxPredict is a secure, phone-friendly web app that helps emergency physicians work out what is behind a poisoning from the first clinical signs. An authorised physician signs in and enters the first one to three symptoms, the patient's age, sex and region, and, when they are known, the route of exposure and the circumstance. The app replies with the most probable poisoning category, the five most likely substances, how confident it is in each answer, and an explanation of which entries drove the prediction.

The models were trained on 27,891 cases from the registry of the Moroccan Poison Control Centre (Centre Anti-Poison et de Pharmacovigilance du Maroc), covering 1981 to 2014. The registry itself is not part of this repository.

## Project layout

```
webapp/
├── app/
│   ├── main.py          API routes, security headers, error handling, serves the front end
│   ├── security.py      Argon2 passwords, server-side sessions, CSRF, rate limiting
│   ├── predictor.py     model loading (checksum-verified), prediction, SHAP explanation
│   ├── features.py      form input to model features (shared with training)
│   ├── schemas.py       strict input validation
│   ├── labels.py        French and English labels for symptoms, categories, regions...
│   ├── db.py            SQLite: users, sessions, audit log (no patient data)
│   └── config.py        settings from the environment or .env
├── static/              front end (plain HTML, CSS and JavaScript, no build step, no external resources)
├── model/               trained bedside models and manifest.json
├── train_app_model.py   retrains the models in model/
├── manage.py            account administration from the command line
├── run.py               starts the server
└── tests/test_api.py    end-to-end API tests (40 checks)
```

## Running it locally

```bash
cd webapp
pip install -r requirements.txt
python manage.py create-user dr.example --name "Dr. Example"     # prints a temporary password
python run.py --dev                                             # http://localhost:8000
```

The first time a user signs in, they are asked to replace the temporary password with their own.

To try the app on a phone connected to the same Wi-Fi, start it with `python run.py --dev --host 0.0.0.0` and open `http://<this-PC's-IP>:8000` on the phone. Development mode allows sign-in over plain http, so only use it on a network you trust.

## Running it in production

The session cookie is marked `Secure`, which means the app has to be served over HTTPS. The easiest way is to put a reverse proxy in front of it. Caddy, for example, obtains and renews certificates on its own. Start the app with `python run.py --behind-proxy` and use a Caddyfile like this one:

```
tox.example.org {
    reverse_proxy 127.0.0.1:8000
}
```

If you would rather not use a proxy, Uvicorn can serve HTTPS directly with your own certificate:

```bash
python run.py --host 0.0.0.0 --port 443 --cert cert.pem --key key.pem
```

In both cases, copy `.env.example` to `.env` and set `TOX_ALLOWED_HOSTS` to your domain. Remember to back up `instance/app.db`, since it holds the accounts and the audit log.

### Managing accounts

There is no public sign-up. An administrator creates each account from the command line and hands over the temporary password.

| Command | What it does |
|---|---|
| `python manage.py create-user <name> [--name "Dr X"] [--role admin]` | Creates an account with a temporary password |
| `python manage.py list-users` | Lists accounts with their last sign-in and whether they are locked or disabled |
| `python manage.py reset-password <name>` | Issues a new temporary password and signs the user out everywhere |
| `python manage.py disable-user <name>` and `enable-user <name>` | Revokes or restores access |
| `python manage.py unlock <name>` | Clears a lockout after failed sign-ins |
| `python manage.py audit` | Shows recent sign-ins, failures and predictions |

## API

Every endpoint except `/api/health` and `/api/auth/login` needs a signed-in session, and every `POST` made after signing in has to send the `X-CSRF-Token` header.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Server status and model version |
| POST | `/api/auth/login` | Takes `{username, password}` and returns a session cookie and a CSRF token |
| POST | `/api/auth/logout` | Ends the session |
| GET | `/api/auth/me` | The current user |
| POST | `/api/auth/change-password` | Takes `{current_password, new_password}` |
| GET | `/api/options` | Symptom, region and other choices for the form, plus the model's test results |
| POST | `/api/predict` | Takes the patient's details and returns the top 5 categories and top 5 substances |
| POST | `/api/explain` | Takes the patient's details, a `target` (`type` or `substance`) and optionally a `class_code`, and returns how much each factor contributed |

Here is an example of the patient details the app sends:

```json
{"symptoms": ["vomissements", "somnolence"], "age_years": 24, "sex": "feminin",
 "region": "fes-boulemane", "route": "orale", "circumstance": "suicidaire"}
```

Unknown values are sent as `null`. Errors always have the same shape: `{"error": {"code": "...", ...}}`.

## Security

Accounts can only be created by an administrator, and the temporary password has to be changed at the first sign-in. Passwords must be at least 12 characters long and are stored as Argon2id hashes.

Sign-in is protected in several ways. A wrong password and an unknown username get exactly the same response, so the app never reveals which usernames exist. After five failed attempts an account is locked for 15 minutes, and sign-in attempts are also rate-limited per IP address.

Sessions use random tokens, and the server only keeps their hashes. The cookie is `HttpOnly; Secure; SameSite=Strict` and carries the `__Host-` prefix. A session ends after 30 minutes without activity or 12 hours in total, and changing your password signs out your other devices.

Every request that changes something needs a CSRF token. Request bodies are capped at 16 KB, every field is validated strictly and unknown fields are rejected. Each user can make up to 60 predictions per minute.

Responses carry a strict Content-Security-Policy (no inline scripts and nothing loaded from other sites), HSTS, `X-Frame-Options: DENY`, `nosniff` and, for API responses, `no-store`. Requests for unexpected host names are refused, and the interactive API documentation is turned off in production.

The models are stored as LightGBM text files rather than pickles, so loading them cannot run code, and their SHA-256 checksums are checked when the server starts.

Patient details are never stored. The audit log only records who made a prediction, when, and with which model version. City names stay in the browser, and only the region is sent to the server.

## The model

`train_app_model.py` trains two LightGBM models on the inputs the form collects: one for the poisoning category (11 classes) and one for the substance (77 classes). It reuses the tuned settings from the research notebooks. Because route and circumstance are optional in the form, they are hidden in a random 25% of the training rows, so the model also learns to cope when they are unknown.

These are the results on the 20% of cases held out for testing:

| | Category: accuracy / weighted F1 / top 3 | Substance: accuracy / top 5 |
|---|---|---|
| Route and circumstance given | 0.605 / 0.584 / 0.901 | 0.330 / 0.608 |
| Route and circumstance unknown | 0.534 / 0.515 / 0.864 | 0.275 / 0.565 |

### Confidence levels

Each prediction, for the category and for the substance separately, is given one of three confidence levels, based on its calibrated probabilities:

| Level | When | What the physician sees |
|---|---|---|
| Confident | The top probability reaches `t_confident` | The single most likely answer |
| Uncertain | Otherwise, if the top 3 together reach `t_shortlist` | The top 3, with advice to consult the Poison Control Centre |
| Low confidence | In all other cases | For the category, the top 3 with advice to consult the Poison Control Centre (the right category is still among them for 83% of these patients). For the substance, no answer by default; the guesses can be shown on request and are marked as unreliable, since the top 3 contain the right one for only 46% of these patients |

On the held-out cases, with route and circumstance given, the levels work out as follows (share of patients, then how often what is shown is correct):

| | Confident (top 1) | Uncertain (top 3) | Low confidence |
|---|---|---|---|
| Category | 22.8% of patients, 86.9% correct | 48.5% of patients, 91.8% correct | 28.7% of patients |
| Substance | 8.5% of patients, 85.2% correct | 7.7% of patients, 68.9% correct | 83.9% of patients |

When route and circumstance are unknown, fewer predictions are confident: 14.0% for the category (83.1% correct) and 2.9% for the substance (74.8% correct).

The calibration temperature and both thresholds are fitted on out-of-fold predictions from the training data, aiming for 85% top-1 and 90% top-3 accuracy for the category and 80% and 70% for the substance. They are saved in `manifest.json` under `models.<target>.confidence`, together with how each level performed on the held-out cases.

### Explanations

The explanations are SHAP values computed by LightGBM itself (`pred_contrib`). They are grouped so that each bar matches something the physician entered: each symptom, age, sex, region, route, circumstance and season. All the symptoms that were not reported are combined into a single bar.

### Updating the model

Run `python train_app_model.py` to retrain. Adding `--full` refits the models on all the data once they have been evaluated, and the confidence rule is refitted the same way; the deployed models were trained with `--full`. Retraining needs the cleaned registry and the tuned parameters from the research project, which are not included in this repository.

Earlier models are kept in `model/archive/<version>/` (not committed), and you can roll back by copying one back into `model/`. You can also replace `model/` with any files that follow the same `manifest.json` layout.

After updating the model, restart the server. No code changes are needed unless the input fields change.

## Tests

```bash
python tests/test_api.py
```

This starts a real server with a throwaway database and runs 40 end-to-end checks covering sign-in, lockout, CSRF protection, input validation, predictions and explanations.
