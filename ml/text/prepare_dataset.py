"""
Prepare symptom-to-disease dataset for ML training.
"""
import os
import json
import pickle
import random
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder


DATA_PATH = os.path.join(os.path.dirname(__file__), "../../data/symptoms_dataset.csv")
JSON_PATH = os.path.join(os.path.dirname(__file__), "../../data/symptoms_dataset.json")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "../../data/processed")
random.seed(42)


DISEASE_SYMPTOM_POOLS = {
    "Dengue": [
        "fever headache muscle pain skin rash chills",
        "high fever severe joint pain rash behind eyes",
        "fever nausea back pain red spots",
        "chills headache eye pain fatigue",
        "fever rash joint pain vomiting",
    ],
    "Malaria": [
        "fever chills sweating cyclic fever",
        "high fever shaking chills profuse sweating",
        "fever every 48 hours chills headache",
        "malaria endemic travel fever chills",
        "fever sweating anemia splenomegaly",
    ],
    "Typhoid": [
        "fever abdominal pain rose spots slow pulse",
        "step ladder fever headache constipation",
        "high fever relative bradycardia abdominal pain",
        "fever rose spots diarrhea fatigue",
        "typhoid fever prolonged headache abdominal discomfort",
    ],
    "Pneumonia": [
        "cough phlegm chest pain breathlessness",
        "high fever productive cough rusty sputum",
        "chest pain worsens on breathing rapid breathing",
        "fever chills shortness of breath chest tightness",
        "persistent cough fever fatigue pleuritic pain",
    ],
    "Heart attack": [
        "chest pain radiating to arm jaw back",
        "severe chest pressure nausea cold sweat",
        "crushing chest pain shortness of breath anxiety",
        "left arm pain chest tightness sweating",
        "chest discomfort dyspnea diaphoresis vomiting",
    ],
    "Diabetes": [
        "excessive thirst frequent urination weight loss",
        "polyuria polydipsia fatigue blurred vision",
        "numbness tingling hands feet high blood sugar",
        "frequent infections slow healing wounds thirst",
        "family history diabetes obesity hyperglycemia",
    ],
    "Migraine": [
        "throbbing headache light sensitivity aura",
        "unilateral headache nausea photophobia phonophobia",
        "pulsating headache visual disturbances vomiting",
        "severe headache triggered by stress sleep loss",
        "migraine with aura sensitivity to sound",
    ],
    "Tuberculosis": [
        "persistent cough blood in sputum weight loss",
        "chronic cough night sweats fever fatigue",
        "hemoptysis chest pain low grade fever",
        "productive cough weight loss appetite loss",
        "tb contact history cough more than 3 weeks",
    ],
    "Jaundice": [
        "yellow skin dark urine abdominal pain",
        "yellow eyes itching pale stools fatigue",
        "hepatitis jaundice right upper quadrant pain",
        "scleral icterus dark urine nausea",
        "liver dysfunction bilirubin high yellowing",
    ],
    "Bronchial Asthma": [
        "wheezing breathlessness night allergies",
        "chest tightness coughing wheeze trigger",
        "shortness of breath inhaler relief wheezing",
        "nocturnal cough dyspnea allergic rhinitis",
        "asthma attack bronchospasm peak flow low",
    ],
    "Gastroenteritis": [
        "vomiting diarrhea dehydration food poisoning",
        "nausea abdominal cramps watery stools",
        "fever vomiting diarrhea abdominal pain",
        "bloody diarrhea severe dehydration weakness",
        "contaminated food stomach cramps loose motion",
    ],
    "Hypertension": [
        "headache nosebleed family history",
        "morning headache dizziness blurred vision",
        "high blood pressure chest discomfort fatigue",
        "epistaxis stress elevated bp no symptoms",
        "chronic hypertension cardiovascular risk dizziness",
    ],
    "Hepatitis B": [
        "yellow skin unprotected sex shared needles",
        "jaundice fatigue abdominal pain dark urine",
        "hepatitis b vaccine absent liver tenderness",
        "nausea vomiting joint pain hepatitis exposure",
        "chronic hepatitis cirrhosis risk appetite loss",
    ],
    "Chicken pox": [
        "itchy rash blisters contact chickenpox",
        "vesicular rash fever malaise contagious",
        "rash crops new spots while old healing",
        "pruritic lesions fluid filled blisters fever",
        "varicella exposure shingles contact immunization",
    ],
}


def build_demo_dataset(n_per_class: int = 25) -> pd.DataFrame:
    records = []
    for disease, symptom_list in DISEASE_SYMPTOM_POOLS.items():
        for _ in range(n_per_class):
            base = " ".join(random.sample(symptom_list, k=random.randint(2, min(4, len(symptom_list)))))
            words = base.split()
            if random.random() < 0.3 and len(words) > 3:
                words.pop(random.randint(0, len(words) - 1))
            if random.random() < 0.3:
                words.append(random.choice(words))
            random.shuffle(words)
            records.append({"symptoms": " ".join(words), "disease": disease})
    df = pd.DataFrame(records)
    print(f"Built demo dataset: {len(df)} rows, {df['disease'].nunique()} classes")
    return df


def load_raw_data() -> pd.DataFrame:
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
        print(f"Loaded CSV: {DATA_PATH} ({len(df)} rows)")
        return df
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            records = json.load(f)
        df = pd.DataFrame(records)
        print(f"Loaded JSON: {JSON_PATH} ({len(df)} rows)")
        return df
    print("WARNING: No dataset file found. Building demo dataset...")
    return build_demo_dataset()


def clean_text(text) -> str:
    if pd.isna(text):
        return ""
    return " ".join(str(text).lower().strip().split())


def prepare_and_save():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    df = load_raw_data()
    df["symptoms"] = df["symptoms"].apply(clean_text)
    df["disease"] = df["disease"].str.strip()

    before = len(df)
    df = df.drop_duplicates(subset=["symptoms", "disease"])
    dups = before - len(df)
    print(f"Duplicates removed: {dups} | Remaining: {len(df)}")

    class_counts = df["disease"].value_counts()
    too_small = class_counts[class_counts < 2].index.tolist()
    if too_small:
        print(f"Classes with <2 samples (will be dropped): {too_small}")
        df = df[~df["disease"].isin(too_small)]

    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X = vectorizer.fit_transform(df["symptoms"])

    le = LabelEncoder()
    y = le.fit_transform(df["disease"])

    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.30, random_state=42, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, random_state=42, stratify=y_temp
    )

    print(f"Train: {X_train.shape[0]} | Val: {X_val.shape[0]} | Test: {X_test.shape[0]}")
    print(f"Classes: {len(le.classes_)}")

    for name, arr in [
        ("X_train.pkl", X_train), ("y_train.pkl", y_train),
        ("X_val.pkl", X_val), ("y_val.pkl", y_val),
        ("X_test.pkl", X_test), ("y_test.pkl", y_test),
    ]:
        pickle.dump(arr, open(os.path.join(OUTPUT_DIR, name), "wb"))

    pickle.dump(vectorizer, open(os.path.join(OUTPUT_DIR, "vectorizer.pkl"), "wb"))
    pickle.dump(le, open(os.path.join(OUTPUT_DIR, "label_encoder.pkl"), "wb"))

    with open(os.path.join(OUTPUT_DIR, "classes.json"), "w") as f:
        json.dump(le.classes_.tolist(), f, indent=2)

    print("Dataset prepared successfully!")
    return X_train, y_train, X_val, y_val, X_test, y_test


def load_dataset():
    if not os.path.exists(os.path.join(OUTPUT_DIR, "X_train.pkl")):
        print("Processed data not found. Running preparation...")
        return prepare_and_save()

    X_train = pickle.load(open(os.path.join(OUTPUT_DIR, "X_train.pkl"), "rb"))
    y_train = pickle.load(open(os.path.join(OUTPUT_DIR, "y_train.pkl"), "rb"))
    X_val   = pickle.load(open(os.path.join(OUTPUT_DIR, "X_val.pkl"), "rb"))
    y_val   = pickle.load(open(os.path.join(OUTPUT_DIR, "y_val.pkl"), "rb"))
    X_test  = pickle.load(open(os.path.join(OUTPUT_DIR, "X_test.pkl"), "rb"))
    y_test  = pickle.load(open(os.path.join(OUTPUT_DIR, "y_test.pkl"), "rb"))

    print(f"Loaded dataset -> Train: {X_train.shape[0]} | Val: {X_val.shape[0]} | Test: {X_test.shape[0]}")
    return X_train, y_train, X_val, y_val, X_test, y_test


if __name__ == "__main__":
    prepare_and_save()
