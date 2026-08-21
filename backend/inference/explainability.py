from typing import Dict
class ExplainabilityEngine:
    def explain(self, disease: str, symptoms: Dict) -> Dict:
        positive = set(symptoms.get("positive", []))
        from backend.inference.predictor import Predictor
        rules = Predictor.DISEASE_RULES.get(disease, [])
        supporting = list(positive & set(rules))
        return {"supporting_symptoms": supporting, "method": "rule_based"}
