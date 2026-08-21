# test_api.py
from fastapi.testclient import TestClient

from backend.main import app


def test_followup_returns_next_question_and_updated_predictions():
	client = TestClient(app)

	initial = client.post(
		"/api/v1/assessment",
		json={"text": "I have cough, wheezing and shortness of breath"},
	)
	assert initial.status_code == 200
	initial_data = initial.json()
	first_question = initial_data["follow_up_question"]
	assert first_question is not None

	followup = client.post(
		f"/api/v1/assessment/{initial_data['session_id']}/followup",
		json={"question_id": first_question["question_id"], "answer": "no"},
	)
	assert followup.status_code == 200
	followup_data = followup.json()

	assert followup_data["next_question"] is not None
	assert followup_data["next_question"]["question_id"] != first_question["question_id"]
	assert followup_data["predictions"] == []
	assert followup_data["assessment_complete"] is False
