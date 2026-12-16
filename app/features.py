"""Turns what a physician enters into the feature row the model expects.

Used by both the training script and the web app, so the two always agree.
The rules mirror `Data_Preprocessing C.ipynb` (age cap, age groups, astronomical seasons).
"""
from datetime import date

import numpy as np

AGE_CAP = 90
MISSING = np.nan


def age_group(age):
    """Registry age group (`Age_INTOX`) from age in years. Boundaries match the cleaned data."""
    if age is None or (isinstance(age, float) and np.isnan(age)):
        return MISSING
    if age < 1:
        return "autre"          # the registry files infants under 1 year as 'autre'
    if age < 5:
        return "bebe marcheur"
    if age < 15:
        return "enfant"
    if age < 20:
        return "adolescent"
    if age < 73:
        return "adulte"
    return "personne agee"


def season(d: date):
    """Astronomical season, same rule as the preprocessing notebook."""
    md = (d.month, d.day)
    if md > (12, 21) or md < (3, 21):
        return "hiver"
    if md <= (6, 21):
        return "printemps"
    if md < (9, 23):
        return "ete"
    return "automne"


def build_row(*, symptoms, age, sex, region, route, circumstance, today: date, symptom_columns: dict):
    """One feature row (dict) for the bedside model.

    symptoms: ordered list of registry symptom names, first = first symptom observed.
    symptom_columns: registry symptom name -> binary column name (from the model manifest).
    Unknown values are passed as None and become missing values, which the model was trained to handle.
    """
    row = {col: 0 for col in symptom_columns.values()}
    for s in symptoms:
        row[symptom_columns[s]] = 1

    if age is None:
        row["age"], row["age_missing"] = MISSING, 1
    else:
        row["age"], row["age_missing"] = float(min(age, AGE_CAP)), 0
    row["Age_INTOX"] = age_group(None if age is None else float(age))

    row["Sexe"] = sex if sex else MISSING
    row["Region"] = region if region else MISSING
    row["Saison"] = season(today)
    row["n_symptoms"] = len(symptoms)
    row["no_symptom_documented"] = int(len(symptoms) == 0)
    row["sym_first"] = symptoms[0] if symptoms else MISSING
    row["Circonstance_2"] = circumstance if circumstance else MISSING
    row["Voie_1"] = route if route else MISSING
    return row
