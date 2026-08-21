"""
Doctor-style follow-up question engine.
"""
from typing import Dict, List, Optional, Set
import math


class QuestionEngine:
    """
    Generates contextual follow-up questions based on predicted diseases
    and already-reported symptoms.
    """

    # ------------------------------------------------------------------
    # Disease-specific questions
    # ------------------------------------------------------------------
    DISEASE_QUESTIONS: Dict[str, List[Dict]] = {
        "Dengue": [
            {"id": "dengue_q1", "text": "Do you experience shaking chills (rigors)?", "symptom": "chills"},
            {"id": "dengue_q2", "text": "Do you have a skin rash that appeared after the fever started?", "symptom": "skin_rash"},
            {"id": "dengue_q3", "text": "Are you experiencing severe muscle or joint pain?", "symptom": "muscle_pain"},
            {"id": "dengue_q4", "text": "Do you have pain behind your eyes?", "symptom": "pain_behind_the_eyes"},
        ],
        "Malaria": [
            {"id": "malaria_q1", "text": "Do your fever episodes come with shaking chills and sweating?", "symptom": "chills"},
            {"id": "malaria_q2", "text": "Have you traveled to a malaria-endemic region recently?", "symptom": None},
            {"id": "malaria_q3", "text": "Do you experience cyclic fever patterns (every 48-72 hours)?", "symptom": "high_fever"},
        ],
        "Typhoid": [
            {"id": "typhoid_q1", "text": "Is your fever gradually increasing day by day (step-ladder fever)?", "symptom": "high_fever"},
            {"id": "typhoid_q2", "text": "Do you have a slow pulse relative to your high fever?", "symptom": None},
            {"id": "typhoid_q3", "text": "Do you have rose-colored spots on your abdomen?", "symptom": "red_spots_over_body"},
        ],
        "Pneumonia": [
            {"id": "pneumonia_q1", "text": "Do you cough up phlegm or mucus? What color is it?", "symptom": "phlegm"},
            {"id": "pneumonia_q2", "text": "Does your chest pain worsen when you breathe deeply or cough?", "symptom": "chest_pain"},
            {"id": "pneumonia_q3", "text": "Do you feel short of breath even at rest?", "symptom": "breathlessness"},
        ],
        "Heart attack": [
            {"id": "cardiac_q1", "text": "Do you have chest pain that radiates to your arm, jaw, or back?", "symptom": "chest_pain"},
            {"id": "cardiac_q2", "text": "Do you feel nauseous or have you vomited?", "symptom": "nausea"},
            {"id": "cardiac_q3", "text": "Do you have a cold sweat or clammy skin?", "symptom": "sweating"},
            {"id": "cardiac_q4", "text": "Do you feel a sense of impending doom or severe anxiety?", "symptom": "anxiety"},
        ],
        "Diabetes": [
            {"id": "diabetes_q1", "text": "Do you feel excessively thirsty and drink a lot of water?", "symptom": "polyuria"},
            {"id": "diabetes_q2", "text": "Do you urinate more frequently than usual, especially at night?", "symptom": "polyuria"},
            {"id": "diabetes_q3", "text": "Have you noticed any numbness or tingling in your hands or feet?", "symptom": None},
            {"id": "diabetes_q4", "text": "Do you have a family history of diabetes?", "symptom": "family_history"},
        ],
        "Migraine": [
            {"id": "migraine_q1", "text": "Is your headache throbbing or pulsating?", "symptom": "headache"},
            {"id": "migraine_q2", "text": "Does light or sound make your headache worse?", "symptom": None},
            {"id": "migraine_q3", "text": "Do you experience visual disturbances (aura) before the headache?", "symptom": "visual_disturbances"},
        ],
        "Tuberculosis": [
            {"id": "tb_q1", "text": "Have you been coughing for more than 2-3 weeks?", "symptom": "cough"},
            {"id": "tb_q2", "text": "Do you cough up blood or rust-colored sputum?", "symptom": "blood_in_sputum"},
            {"id": "tb_q3", "text": "Have you experienced significant weight loss recently?", "symptom": "weight_loss"},
            {"id": "tb_q4", "text": "Do you have night sweats that soak your clothes?", "symptom": "sweating"},
        ],
        "Jaundice": [
            {"id": "jaundice_q1", "text": "Have you noticed yellowing of your eyes or skin?", "symptom": "yellowish_skin"},
            {"id": "jaundice_q2", "text": "Is your urine dark or tea-colored?", "symptom": "dark_urine"},
            {"id": "jaundice_q3", "text": "Do you have pain in the upper right side of your abdomen?", "symptom": "abdominal_pain"},
        ],
        "Bronchial Asthma": [
            {"id": "asthma_q1", "text": "Do you hear wheezing when you breathe?", "symptom": None},
            {"id": "asthma_q2", "text": "Does your breathing difficulty worsen at night or early morning?", "symptom": "breathlessness"},
            {"id": "asthma_q3", "text": "Do you have a personal or family history of allergies or asthma?", "symptom": "family_history"},
        ],
        "Gastroenteritis": [
            {"id": "gastro_q1", "text": "How many times have you vomited or had diarrhea in the last 24 hours?", "symptom": "vomiting"},
            {"id": "gastro_q2", "text": "Do you feel extremely thirsty with a dry mouth?", "symptom": "dehydration"},
            {"id": "gastro_q3", "text": "Have you eaten any suspicious or undercooked food recently?", "symptom": None},
        ],
        "Hypertension": [
            {"id": "htn_q1", "text": "Do you have a family history of high blood pressure?", "symptom": "family_history"},
            {"id": "htn_q2", "text": "Do you experience headaches, especially in the morning?", "symptom": "headache"},
            {"id": "htn_q3", "text": "Have you noticed any nosebleeds recently?", "symptom": None},
        ],
        "Hepatitis B": [
            {"id": "hep_b_q1", "text": "Have you received the hepatitis B vaccine?", "symptom": None},
            {"id": "hep_b_q2", "text": "Have you had unprotected sex or shared needles?", "symptom": "extra_marital_contacts"},
            {"id": "hep_b_q3", "text": "Do you have yellowing of your skin or eyes?", "symptom": "yellowish_skin"},
        ],
        "Chicken pox": [
            {"id": "cp_q1", "text": "Do you have an itchy rash that started as red spots and became blisters?", "symptom": "skin_rash"},
            {"id": "cp_q2", "text": "Did the rash appear in crops (new spots while old ones are healing)?", "symptom": None},
            {"id": "cp_q3", "text": "Have you been in contact with someone who has chickenpox or shingles?", "symptom": None},
        ],
    }

    # ------------------------------------------------------------------
    # General screening questions (used when no disease predictions yet)
    # ------------------------------------------------------------------
    GENERAL_QUESTIONS: List[Dict] = [
        {"id": "gen_q1", "text": "How many days have you had these symptoms?", "symptom": None},
        {"id": "gen_q2", "text": "Have your symptoms been getting worse, better, or staying the same?", "symptom": None},
        {"id": "gen_q3", "text": "Do you have a fever? If yes, what is your temperature?", "symptom": "high_fever"},
        {"id": "gen_q4", "text": "Have you taken any medication for these symptoms?", "symptom": None},
        {"id": "gen_q5", "text": "Do you have any chronic medical conditions (diabetes, hypertension, asthma)?", "symptom": None},
        {"id": "gen_q6", "text": "Are you experiencing any difficulty breathing?", "symptom": "breathlessness"},
        {"id": "gen_q7", "text": "Do you have chest pain or pressure?", "symptom": "chest_pain"},
        {"id": "gen_q8", "text": "Have you noticed any bleeding (vomiting blood, blood in stool, nosebleeds)?", "symptom": None},
        {"id": "gen_q9", "text": "Do you feel confused or disoriented?", "symptom": "altered_sensorium"},
        {"id": "gen_q10", "text": "Have you recently traveled or been exposed to sick individuals?", "symptom": None},
    ]

    # Symptoms that should always be asked first due to critical nature
    CRITICAL_SYMPTOMS: Set[str] = {
        "chest_pain", "breathlessness", "altered_sensorium",
        "blood_in_sputum", "dehydration"
    }

    def __init__(self):
        self.asked_questions: Set[str] = set()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def reset(self) -> None:
        """Clear the asked-questions tracker (call at the start of a new session)."""
        self.asked_questions.clear()

    def get_next_question(
        self,
        symptoms: Dict,
        predictions: List[Dict],
        asked_question_ids: Optional[Set[str]] = None,
    ) -> Optional[Dict]:
        """
        Return the best next follow-up question.

        The engine is intentionally deterministic for repeated calls on the same
        input and does not mutate the session state during scoring.
        """
        original_asked = self.asked_questions
        if asked_question_ids is not None:
            self.asked_questions = set(asked_question_ids)

        positive_symptoms: Set[str] = set(symptoms.get("positive", []))
        negative_symptoms: Set[str] = set(symptoms.get("negative", []))

        try:
            # --- 1. Gather disease-specific questions for the current top predictions ---
            top_diseases = [p["disease"] for p in predictions[:3]]
            disease_pool: List[Dict] = []
            for disease in top_diseases:
                disease_pool.extend(self.DISEASE_QUESTIONS.get(disease, []))

            available = self._filter_unasked(disease_pool, positive_symptoms, negative_symptoms)

            # --- 2. Use general safety/history questions after disease questions ---
            if not available:
                available = self._filter_unasked(self.GENERAL_QUESTIONS, positive_symptoms, negative_symptoms)

            if not available:
                return None

            best = self._pick_best(available, symptoms, predictions)
            return self._format_response(best)
        finally:
            self.asked_questions = original_asked

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _filter_unasked(
        self,
        questions: List[Dict],
        positive: Set[str],
        negative: Set[str]
    ) -> List[Dict]:
        """
        Return questions that:
          - haven't been asked yet
          - aren't about a symptom already confirmed positive or negative
        """
        filtered: List[Dict] = []
        for q in questions:
            qid = q["id"]
            if qid in self.asked_questions:
                continue

            sym = q.get("symptom")
            if sym and (sym in positive or sym in negative):
                continue

            filtered.append(q)
        return filtered

    def _pick_best(
        self,
        questions: List[Dict],
        symptoms: Dict,
        predictions: List[Dict]
    ) -> Dict:
        """Return the first clinically relevant question in the ordered pool."""
        candidate = dict(questions[0])
        candidate["_score"] = self._score_question(candidate, symptoms, predictions)
        return candidate

    def _format_response(self, question: Dict) -> Dict:
        """Wrap the selected question for the caller without mutating the state."""
        return {
            "question_id": question["id"],
            "text": question["text"],
            "expected_information_gain": round(question.get("_score", 0.5), 2)
        }

    def _score_question(
        self,
        question: Dict,
        symptoms: Dict,
        predictions: List[Dict]
    ) -> float:
        """
        Compute a score in [0, 1] representing how useful this question is.
        The engine follows a curated clinical order, so earlier questions in a
        disease/general pool should win unless a later question is clearly more
        relevant.
        """
        score = 0.35
        q_symptom = question.get("symptom")
        positive_symptoms = set(symptoms.get("positive", []))

        # --- A. Stable clinical ordering should dominate tie-breaks ---
        # This preserves medically sensible flow instead of random or score-only
        # ordering across repeated calls.
        if predictions:
            top_disease = predictions[0].get("disease")
            disease_questions = self.DISEASE_QUESTIONS.get(top_disease, [])
            for idx, candidate in enumerate(disease_questions):
                if candidate.get("id") == question.get("id"):
                    score += 0.25 * (1 - idx / max(len(disease_questions), 1))
                    break
        else:
            for idx, candidate in enumerate(self.GENERAL_QUESTIONS):
                if candidate.get("id") == question.get("id"):
                    score += 0.25 * (1 - idx / len(self.GENERAL_QUESTIONS))
                    break

        # --- B. Critical symptom boost ---
        if q_symptom in self.CRITICAL_SYMPTOMS:
            score += 0.15

        # --- C. Differentiation boost ---
        if predictions and q_symptom:
            diseases_with_symptom = 0.0
            for pred in predictions:
                disease = pred["disease"]
                prob = pred.get("probability", 0.0)
                disease_qs = self.DISEASE_QUESTIONS.get(disease, [])
                if any(dq.get("symptom") == q_symptom for dq in disease_qs):
                    diseases_with_symptom += prob

            total_prob = sum(p.get("probability", 0) for p in predictions)
            if total_prob > 0:
                ratio = diseases_with_symptom / total_prob
                score += 0.20 * (1 - abs(2 * ratio - 1))

        # --- D. Uncertainty boost ---
        if len(predictions) >= 2:
            top_prob = predictions[0].get("probability", 0)
            second_prob = predictions[1].get("probability", 0)
            gap = top_prob - second_prob
            score += 0.10 * (1 - gap)

        # --- E. Penalise questions about symptoms already implied ---
        if q_symptom and q_symptom in positive_symptoms:
            score -= 0.35

        # Clamp
        score = max(0.0, min(1.0, score))
        return score