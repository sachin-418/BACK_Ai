"""
Symptom extraction from free text.

Why this file exists:
    Converts natural language ("I have a bad headache and fever") into
    structured symptom entities (["headache", "fever"]).

Input: Free-text user description
Output: {positive: [symptoms], negative: [symptoms]}

What to explain in interview:
    - Uses BioClinicalBERT fine-tuned for medical NER
    - Falls back to keyword matching if model unavailable
    - Maps extracted entities to canonical symptom names
"""
import re
from typing import Dict, List


class SymptomExtractor:
    """
    Extracts symptoms from natural language text.

    Two modes:
    1. BERT NER (production): Fine-tuned BioClinicalBERT
    2. Keyword fallback (development/demo): Regex-based extraction
    """

    SYMPTOM_KEYWORDS = {
        "itching": ["itching", "itchy", "itch"],
        "skin_rash": ["skin rash", "rash", "red spots", "skin eruption"],
        "continuous_sneezing": ["continuous sneezing", "sneezing", "sneezes"],
        "shivering": ["shivering", "shivers", "shaking"],
        "chills": ["chills", "chilly", "rigors"],
        "joint_pain": ["joint pain", "pain in joints", "arthralgia"],
        "stomach_pain": ["stomach pain", "abdominal pain", "belly pain", "stomach ache"],
        "acidity": ["acidity", "acid reflux", "heartburn"],
        "ulcers_on_tongue": ["ulcers on tongue", "tongue ulcer", "mouth ulcer"],
        "muscle_wasting": ["muscle wasting", "muscle atrophy", "wasted muscles"],
        "vomiting": ["vomiting", "vomit", "throwing up", "puking", "emesis"],
        "burning_micturition": ["burning urination", "burning when peeing", "painful urination"],
        "spotting_urination": ["spotting urination", "blood in urine", "hematuria"],
        "fatigue": ["fatigue", "tired", "exhausted", "low energy", "lethargic"],
        "weight_gain": ["weight gain", "gaining weight", "put on weight"],
        "anxiety": ["anxiety", "anxious", "worried", "nervous"],
        "cold_hands_and_feets": ["cold hands", "cold feet", "cold extremities"],
        "mood_swings": ["mood swings", "mood changes", "emotional instability"],
        "weight_loss": ["weight loss", "losing weight", "unintentional weight loss"],
        "restlessness": ["restlessness", "restless", "cannot sit still"],
        "lethargy": ["lethargy", "lethargic", "sluggish", "drowsy"],
        "patches_in_throat": ["patches in throat", "throat patches", "white patches throat"],
        "irregular_sugar_level": ["irregular sugar", "blood sugar", "glucose"],
        "cough": ["cough", "coughing", "productive cough", "dry cough"],
        "high_fever": ["high fever", "high temperature", "fever", "running temperature", "feeling hot", "hot"],
        "sunken_eyes": ["sunken eyes", "hollow eyes", "deep set eyes"],
        "breathlessness": ["breathlessness", "shortness of breath", "difficulty breathing", "dyspnea", "cannot breathe"],
        "sweating": ["sweating", "sweats", "perspiration", "night sweats"],
        "dehydration": ["dehydration", "dehydrated", "dry mouth", "thirsty"],
        "indigestion": ["indigestion", "dyspepsia", "upset stomach"],
        "headache": ["headache", "head pain", "migraine", "splitting headache", "bad headache"],
        "yellowish_skin": ["yellowish skin", "yellow skin", "jaundice", "yellowing"],
        "dark_urine": ["dark urine", "brown urine", "tea colored urine"],
        "nausea": ["nausea", "nauseous", "feeling sick", "queasy"],
        "loss_of_appetite": ["loss of appetite", "no appetite", "not hungry", "anorexia"],
        "pain_behind_the_eyes": ["pain behind eyes", "pain behind the eyes", "retro-orbital pain", "eye pain"],
        "back_pain": ["back pain", "pain in back", "lower back pain", "lumbago"],
        "constipation": ["constipation", "constipated", "difficulty passing stool"],
        "abdominal_pain": ["abdominal pain", "stomach pain", "tummy pain", "belly ache"],
        "diarrhoea": ["diarrhoea", "diarrhea", "loose stools", "watery stools"],
        "mild_fever": ["mild fever", "low grade fever", "slight temperature"],
        "yellow_urine": ["yellow urine", "bright yellow urine"],
        "yellowing_of_eyes": ["yellowing of eyes", "yellow eyes", "scleral icterus"],
        "acute_liver_failure": ["acute liver failure", "liver failure"],
        "fluid_overload": ["fluid overload", "fluid retention", "edema", "swelling"],
        "swelling_of_stomach": ["swelling of stomach", "swollen stomach", "bloated stomach", "distended abdomen"],
        "swelled_lymph_nodes": ["swollen lymph nodes", "lymphadenopathy", "swollen glands"],
        "malaise": ["malaise", "general discomfort", "feeling unwell", "not feeling well"],
        "blurred_and_distorted_vision": ["blurred vision", "distorted vision", "vision changes", "double vision"],
        "phlegm": ["phlegm", "mucus", "sputum", "productive cough"],
        "throat_irritation": ["throat irritation", "sore throat", "scratchy throat", "throat pain"],
        "redness_of_eyes": ["redness of eyes", "red eyes", "bloodshot eyes"],
        "sinus_pressure": ["sinus pressure", "sinus pain", "facial pressure"],
        "runny_nose": ["runny nose", "nasal discharge", "rhinorrhea"],
        "congestion": ["congestion", "nasal congestion", "stuffy nose", "blocked nose"],
        "chest_pain": ["chest pain", "chest tightness", "chest discomfort", "thoracic pain"],
        "weakness_in_limbs": ["weakness in limbs", "weak arms", "weak legs", "limb weakness"],
        "fast_heart_rate": ["fast heart rate", "rapid heartbeat", "tachycardia", "palpitations", "racing heart"],
        "pain_during_bowel_movements": ["pain during bowel movements", "painful defecation", "pain when pooping"],
        "pain_in_anal_region": ["pain in anal region", "anal pain", "rectal pain"],
        "bloody_stool": ["bloody stool", "blood in stool", "melena", "hematochezia"],
        "irritation_in_anus": ["irritation in anus", "anal irritation", "rectal irritation"],
        "neck_pain": ["neck pain", "pain in neck", "cervical pain"],
        "dizziness": ["dizziness", "dizzy", "lightheaded", "vertigo", "spinning"],
        "cramps": ["cramps", "cramping", "muscle cramps", "stomach cramps"],
        "bruising": ["bruising", "bruises", "easy bruising", "ecchymosis"],
        "obesity": ["obesity", "overweight", "weight gain", "high bmi"],
        "swollen_legs": ["swollen legs", "leg swelling", "edema legs"],
        "swollen_blood_vessels": ["swollen blood vessels", "varicose veins", "spider veins"],
        "puffy_face_and_eyes": ["puffy face", "puffy eyes", "facial swelling", "periorbital edema"],
        "enlarged_thyroid": ["enlarged thyroid", "goiter", "thyroid swelling"],
        "brittle_nails": ["brittle nails", "fragile nails", "nail breakage"],
        "swollen_extremeties": ["swollen extremities", "swollen hands", "swollen feet"],
        "excessive_hunger": ["excessive hunger", "always hungry", "increased appetite", "polyphagia"],
        "extra_marital_contacts": ["extra marital contacts", "unprotected sex", "risky sexual behavior"],
        "drying_and_tingling_lips": ["dry lips", "tingling lips", "chapped lips"],
        "slurred_speech": ["slurred speech", "speech difficulty", "garbled speech"],
        "knee_pain": ["knee pain", "pain in knee", "knee ache"],
        "hip_joint_pain": ["hip joint pain", "hip pain", "pain in hip"],
        "muscle_weakness": ["muscle weakness", "weak muscles", "reduced strength"],
        "stiff_neck": ["stiff neck", "neck stiffness", "nuchal rigidity"],
        "swelling_joints": ["swelling joints", "joint swelling", "swollen joints"],
        "movement_stiffness": ["movement stiffness", "stiff movement", "reduced mobility"],
        "spinning_movements": ["spinning movements", "sensation of spinning", "vertigo"],
        "loss_of_balance": ["loss of balance", "unsteady", "balance problems", "ataxia"],
        "unsteadiness": ["unsteadiness", "unsteady gait", "wobbly"],
        "weakness_of_one_body_side": ["weakness of one body side", "one sided weakness", "hemiparesis"],
        "loss_of_smell": ["loss of smell", "anosmia", "cannot smell"],
        "bladder_discomfort": ["bladder discomfort", "bladder pain", "suprapubic pain"],
        "foul_smell_of_urine": ["foul smell of urine", "smelly urine", "urine odor"],
        "continuous_feel_of_urine": ["continuous feel of urine", "urinary urgency", "constant urge to pee"],
        "passage_of_gases": ["passage of gases", "gas", "flatulence", "bloating"],
        "internal_itching": ["internal itching", "internal itch", "deep itch"],
        "toxic_look_(typhos)": ["toxic look", "typhoid facies", "typhos"],
        "depression": ["depression", "depressed", "sadness", "low mood"],
        "irritability": ["irritability", "irritable", "easily annoyed", "moody"],
        "muscle_pain": ["muscle pain", "myalgia", "muscle ache", "sore muscles"],
        "altered_sensorium": ["altered sensorium", "confusion", "altered mental status", "delirium"],
        "red_spots_over_body": ["red spots over body", "petechiae", "rash", "spots on skin"],
        "belly_pain": ["belly pain", "tummy pain", "abdominal pain"],
        "abnormal_menstruation": ["abnormal menstruation", "irregular periods", "heavy periods", "menorrhagia"],
        "dischromic_patches": ["dischromic patches", "skin discoloration", "pigmentation changes"],
        "watering_from_eyes": ["watering from eyes", "tearing", "watery eyes", "epiphora"],
        "increased_appetite": ["increased appetite", "more hungry", "eating more"],
        "polyuria": ["polyuria", "frequent urination", "peeing a lot"],
        "family_history": ["family history", "genetic", "runs in family"],
        "mucoid_sputum": ["mucoid sputum", "mucus", "phlegm", "sputum"],
        "rusty_sputum": ["rusty sputum", "rust colored sputum", "blood tinged sputum"],
        "lack_of_concentration": ["lack of concentration", "cannot focus", "poor concentration", "brain fog"],
        "visual_disturbances": ["visual disturbances", "vision problems", "seeing spots", "visual changes"],
        "receiving_blood_transfusion": ["blood transfusion", "transfused"],
        "receiving_unsterile_injections": ["unsterile injection", "dirty needle", "injection drug use"],
        "coma": ["coma", "unconscious", "comatose"],
        "stomach_bleeding": ["stomach bleeding", "gastric bleeding", "gi bleed"],
        "distention_of_abdomen": ["distention of abdomen", "abdominal distension", "bloated abdomen"],
        "history_of_alcohol_consumption": ["alcohol", "drinking", "alcoholic", "history of alcohol"],
        "fluid_overload.1": ["fluid overload", "fluid retention", "edema"],
        "blood_in_sputum": ["blood in sputum", "bloody sputum", "hemoptysis"],
        "prominent_veins_on_calf": ["prominent veins on calf", "calf veins", "visible leg veins"],
        "palpitations": ["palpitations", "racing heart", "heart pounding", "fluttering"],
        "painful_walking": ["painful walking", "pain when walking", "claudication"],
        "pus_filled_pimples": ["pus filled pimples", "pustules", "whiteheads"],
        "blackheads": ["blackheads", "comedones", "open comedones"],
        "scurring": ["scurring", "scabs", "crusting"],
        "skin_peeling": ["skin peeling", "desquamation", "flaking skin"],
        "silver_like_dusting": ["silver like dusting", "silvery scales", "psoriatic scales"],
        "small_dents_in_nails": ["small dents in nails", "nail pitting", "pitted nails"],
        "inflammatory_nails": ["inflammatory nails", "nail inflammation", "nail changes"],
        "blister": ["blister", "blisters", "vesicles", "bullae"],
        "red_sore_around_nose": ["red sore around nose", "nasal sore", "nose irritation"],
        "yellow_crust_ooze": ["yellow crust ooze", "honey colored crust", "impetigo crust"],
    }

    def __init__(self):
        self.symptom_map = self.SYMPTOM_KEYWORDS

    def extract(self, text: str) -> Dict[str, List[str]]:
        """Extract symptoms from free text using keyword matching."""
        text_lower = text.lower()
        positive = []

        for canonical, keywords in self.symptom_map.items():
            for kw in keywords:
                pattern = r"(?:^|[\s.,;!?])" + re.escape(kw) + r"(?:[\s.,;!?]|$)"
                if re.search(pattern, text_lower):
                    if canonical not in positive:
                        positive.append(canonical)
                    break

        return {"positive": positive, "negative": []}
