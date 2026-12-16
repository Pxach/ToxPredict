# ToxPredict

ToxPredict is a phone-friendly web app that helps emergency physicians work out what is behind a poisoning from the first clinical signs. It was built as part of a master's thesis on predicting poisoning agents with machine learning.

The models were trained on 27,891 cases from the registry of the Moroccan Poison Control Centre (Centre Anti-Poison et de Pharmacovigilance du Maroc), covering 1980 to 2014. The registry itself is not part of this repository.

ToxPredict is a decision support tool. It does not replace clinical examination or the advice of a Poison Control Centre.

## What it does

A physician signs in and enters what is usually known at the bedside: the first one to three symptoms in the order they appeared, the patient's age, sex and region, and, when they are known, the route of exposure and the circumstance of the poisoning.

The app then shows:

1. the most probable poisoning category, out of 11 (medicines, pesticides, plants, household products and so on)
2. the five most likely substances, out of 77
3. how confident the model is in each answer, and advice to consult the Poison Control Centre when it is unsure
4. an explanation of which of the entered details pushed the prediction towards each result

The interface is available in French and English and can be added to a phone's home screen like an app. Patient details are never stored: the app only keeps a log of who made a prediction, when, and with which model version.

## Tech stack

| Part | Tool | Why we chose it |
|---|---|---|
| Language | Python | The whole modelling pipeline is in Python, so the app reuses the training code and always builds features exactly as they were built in training |
| Web framework | FastAPI, run by Uvicorn | Validates every request automatically and lets each route declare its security requirements, without the weight of a full framework like Django |
| Input validation | Pydantic | Strict schemas: unknown fields, unknown symptom codes and out-of-range values are rejected before reaching the model |
| Database | SQLite | Only stores accounts, sessions and an audit log, so a single file with no database server to install or maintain is enough |
| Passwords | Argon2id | The current recommended password hashing algorithm, designed to make cracking stolen hashes slow and expensive |
| Model | LightGBM | The best performing model in our experiments; saved as plain text files rather than pickles, so loading a model cannot run code |
| Explanations | SHAP values computed by LightGBM | Exact and fast, with no extra library needed |
| Front end | Plain HTML, CSS and JavaScript | Only a few screens, so no framework or build step is needed, and nothing is loaded from other websites |

Sign-in is protected by account lockout, rate limiting, secure session cookies and CSRF tokens, and accounts can only be created by an administrator.

## The model

Two LightGBM models are trained on the details the form collects: one predicts the poisoning category and the other the substance. The season is filled in automatically from the current date. Because route and circumstance are optional, they were hidden in a random 25% of the training cases, so the models also learned to predict well when they are unknown.

These are the results on 20% of the cases, held out for testing:

| | Category: accuracy / top 3 | Substance: accuracy / top 5 |
|---|---|---|
| Route and circumstance given | 60.5% / 90.1% | 33.0% / 60.8% |
| Route and circumstance unknown | 53.4% / 86.4% | 27.5% / 56.5% |

**Confidence levels.** The model's probabilities are calibrated, and each answer is given one of three levels. When the model is *confident*, it shows a single answer; on the test cases, a confident category was correct 86.9% of the time. When it is *uncertain*, it shows its top three and advises consulting the Poison Control Centre; the right category was among those three 91.8% of the time. When confidence is *low*, the app says so clearly, and for substances it gives no answer unless the physician asks to see the (unreliable) guesses.

**Explanations.** For any result, the physician can see how much each entered detail (each symptom, age, sex, region, route, circumstance and season) counted for or against it. The values are SHAP contributions, grouped so that every bar matches something the physician entered.

## Trying it locally

You need Python 3.10 or newer.

```bash
git clone https://github.com/Pxach/ToxPredict.git
cd ToxPredict
pip install -r requirements.txt
```

Create an account. The command prints a temporary password:

```bash
python manage.py create-user dr.example --name "Dr. Example"
```

Start the app:

```bash
python run.py --dev
```

Then open http://localhost:8000, sign in as `dr.example` with the temporary password, and choose your own password when asked.

To try it on your phone, connect it to the same Wi-Fi network, start the app with `python run.py --dev --host 0.0.0.0` and open `http://<your-computer's-IP>:8000` on the phone. Development mode is meant for testing only, so use it on a network you trust.
