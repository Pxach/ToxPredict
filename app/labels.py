"""Human-readable labels (French / English) for the values the model uses.

The model works with the raw codes from the registry (lower-case French, no accents).
Everything shown to a physician goes through this file, so translations live in one place.
"""

# symptom name as stored in the registry  ->  (French, English)
SYMPTOMS = {
    "vomissements": ("Vomissements", "Vomiting"),
    "douleurs digestives": ("Douleurs digestives", "Abdominal pain"),
    "nausees": ("Nausées", "Nausea"),
    "cephalees": ("Céphalées", "Headache"),
    "vertiges": ("Vertiges", "Dizziness"),
    "dyspnee": ("Dyspnée", "Dyspnoea"),
    "tachycardie": ("Tachycardie", "Tachycardia"),
    "obnubilation": ("Obnubilation", "Obtundation"),
    "somnolence": ("Somnolence", "Drowsiness"),
    "agitation": ("Agitation", "Agitation"),
    "asthenie": ("Asthénie", "Asthenia (weakness)"),
    "hypotension": ("Hypotension", "Hypotension"),
    "diarrhee": ("Diarrhée", "Diarrhoea"),
    "coma": ("Coma", "Coma"),
    "bradycardie": ("Bradycardie", "Bradycardia"),
    "polypnee": ("Polypnée", "Tachypnoea"),
    "hypersialorrhee": ("Hypersialorrhée", "Hypersalivation"),
    "myosis": ("Myosis", "Miosis"),
    "encombrement": ("Encombrement bronchique", "Bronchial congestion"),
    "secheresse de la bouche": ("Sécheresse de la bouche", "Dry mouth"),
    "hypotonie": ("Hypotonie", "Hypotonia"),
    "convulsions": ("Convulsions", "Seizures"),
    "mydriase": ("Mydriase", "Mydriasis"),
    "trouble de conscience": ("Trouble de conscience", "Impaired consciousness"),
    "hematemese": ("Hématémèse", "Haematemesis"),
    "hypertension": ("Hypertension", "Hypertension"),
    "conscient": ("Conscient", "Conscious"),
    "trouble du rythme": ("Trouble du rythme", "Arrhythmia"),
    "hypertonie": ("Hypertonie", "Hypertonia"),
    "collapsus": ("Collapsus", "Circulatory collapse"),
    "epigastralgie": ("Épigastralgie", "Epigastric pain"),
    "defense abdominale": ("Défense abdominale", "Abdominal guarding"),
    "apnee": ("Apnée", "Apnoea"),
    "tremblements": ("Tremblements", "Tremors"),
    "deficit moteur": ("Déficit moteur", "Motor deficit"),
    "coma : stade 1": ("Coma stade 1", "Coma, stage 1"),
    "detresse respiratoire": ("Détresse respiratoire", "Respiratory distress"),
    "ventre chirurgical": ("Ventre chirurgical", "Acute surgical abdomen"),
    "sueurs": ("Sueurs", "Sweating"),
    "odeur de l'haleine": ("Odeur de l'haleine", "Abnormal breath odour"),
    "syndrome extrapyramidal": ("Syndrome extrapyramidal", "Extrapyramidal syndrome"),
    "contracture abdominale": ("Contracture abdominale", "Abdominal rigidity"),
    "frissons": ("Frissons", "Chills"),
    "cyanose": ("Cyanose", "Cyanosis"),
    "anxiete": ("Anxiété", "Anxiety"),
    "etat de malaise": ("État de malaise", "Malaise"),
    "choc": ("Choc", "Shock"),
    "trouble caracteriels (agressivite, negativisme)": (
        "Troubles du comportement (agressivité, négativisme)",
        "Behavioural disturbance (aggression, negativism)"),
    "douleurs thoraciques": ("Douleurs thoraciques", "Chest pain"),
    "mouvements anormaux": ("Mouvements anormaux", "Abnormal movements"),
    "hyperthermie": ("Hyperthermie", "Hyperthermia"),
    "coma : stade 3": ("Coma stade 3", "Coma, stage 3"),
    "calme": ("Calme", "Calm"),
    "coma : stade 2": ("Coma stade 2", "Coma, stage 2"),
    "hallucinations": ("Hallucinations", "Hallucinations"),
    "deficit sensitif": ("Déficit sensitif", "Sensory deficit"),
    "perte de connaissance": ("Perte de connaissance", "Loss of consciousness"),
    "pouls imprenable": ("Pouls imprenable", "Impalpable pulse"),
    "constipation": ("Constipation", "Constipation"),
}

CATEGORIES = {
    "medicaments": ("Médicaments", "Medicines"),
    "pesticides et produits agricoles": ("Pesticides et produits agricoles", "Pesticides & agricultural products"),
    "drogues": ("Drogues", "Drugs of abuse"),
    "produits menagers": ("Produits ménagers", "Household products"),
    "produits industriels": ("Produits industriels", "Industrial products"),
    "plantes": ("Plantes", "Plants"),
    "produits mineraux": ("Produits minéraux", "Mineral products"),
    "aliments": ("Aliments", "Food"),
    "cosmetiques": ("Cosmétiques", "Cosmetics"),
    "produits gazeux": ("Produits gazeux", "Toxic gases"),
    "animaux": ("Animaux", "Animals"),
}

# The registry uses Morocco's 16 regions (2009 division). Main cities help the physician find the right one.
REGIONS = {
    "grand casablanca": ("Grand Casablanca", ["Casablanca", "Mohammedia"]),
    "rabat-sale-zemmour-zaer": ("Rabat-Salé-Zemmour-Zaër", ["Rabat", "Salé", "Témara", "Khémisset", "Skhirat"]),
    "oriental": ("Oriental", ["Oujda", "Nador", "Berkane", "Taourirt", "Jerada", "Figuig"]),
    "tadla-azilal": ("Tadla-Azilal", ["Béni Mellal", "Fquih Ben Salah", "Azilal", "Kasba Tadla"]),
    "meknes-tafilalt": ("Meknès-Tafilalet", ["Meknès", "Errachidia", "Khénifra", "Ifrane", "Midelt", "Azrou"]),
    "marrakech-tensift-al haouz": ("Marrakech-Tensift-Al Haouz",
                                   ["Marrakech", "Essaouira", "El Kelâa des Sraghna", "Chichaoua"]),
    "tanger-tetouan": ("Tanger-Tétouan", ["Tanger", "Tétouan", "Larache", "Ksar El Kébir", "Chefchaouen", "Fnideq"]),
    "souss-massa-daraa": ("Souss-Massa-Drâa",
                          ["Agadir", "Inezgane", "Taroudant", "Tiznit", "Ouarzazate", "Zagora"]),
    "chaouia-ouardigha": ("Chaouia-Ouardigha", ["Settat", "Khouribga", "Berrechid", "Benslimane"]),
    "gharb-chrarda-beni hssen": ("Gharb-Chrarda-Béni Hssen", ["Kénitra", "Sidi Kacem", "Sidi Slimane", "Souk El Arbaa"]),
    "doukkala-abda": ("Doukkala-Abda", ["El Jadida", "Safi", "Azemmour", "Sidi Bennour"]),
    "fes-boulemane": ("Fès-Boulemane", ["Fès", "Sefrou", "Boulemane"]),
    "taza-al hoceima-taounate": ("Taza-Al Hoceïma-Taounate", ["Taza", "Al Hoceïma", "Taounate", "Guercif"]),
    "guelmim-es semara": ("Guelmim-Es Semara", ["Guelmim", "Tan-Tan", "Es-Semara", "Assa"]),
    "laayoune-boujdour-sakia el hamra": ("Laâyoune-Boujdour-Sakia El Hamra", ["Laâyoune", "Boujdour"]),
    "autre": ("Autre / hors Maroc", []),
}

SEXES = {"feminin": ("Féminin", "Female"), "masculin": ("Masculin", "Male")}

ROUTES = {
    "orale": ("Orale", "Oral"),
    "inhalation": ("Inhalation", "Inhalation"),
    "cutanee": ("Cutanée", "Skin"),
    "autre": ("Autre", "Other"),
}

CIRCUMSTANCES = {
    "suicidaire": ("Tentative de suicide", "Suicide attempt"),
    "toxicomanie": ("Toxicomanie", "Substance misuse"),
    "criminelle": ("Criminelle (par un tiers)", "Criminal (by a third party)"),
    "avortement": ("Tentative d'avortement", "Abortion attempt"),
}

SEASONS = {
    "hiver": ("Hiver", "Winter"),
    "printemps": ("Printemps", "Spring"),
    "ete": ("Été", "Summer"),
    "automne": ("Automne", "Autumn"),
}

AGE_GROUPS = {
    "autre": ("Nourrisson (< 1 an)", "Infant (< 1 year)"),
    "bebe marcheur": ("Jeune enfant (1–4 ans)", "Toddler (1–4 years)"),
    "enfant": ("Enfant (5–14 ans)", "Child (5–14 years)"),
    "adolescent": ("Adolescent (15–19 ans)", "Adolescent (15–19 years)"),
    "adulte": ("Adulte (20–72 ans)", "Adult (20–72 years)"),
    "personne agee": ("Personne âgée (73 ans et +)", "Older adult (73+ years)"),
}


def pair(table, code):
    """(fr, en) for a code, falling back to the code itself."""
    v = table.get(code)
    if v is None:
        s = str(code)
        return (s[:1].upper() + s[1:], s[:1].upper() + s[1:])
    return v[0], v[1] if isinstance(v[1], str) else v[0]


def substance_label(code, category):
    """(fr, en) label for a substance. Pooled classes ('autre_*', '*_inconnu') are spelled out."""
    cat_fr, cat_en = pair(CATEGORIES, category)
    if code.startswith("autre_"):
        return f"Autre — {cat_fr.lower()}", f"Other {cat_en.lower()}"
    if code.endswith("_inconnu"):
        return f"Non identifié — {cat_fr.lower()}", f"Unidentified {cat_en.lower()}"
    s = code[:1].upper() + code[1:]
    return s, s
