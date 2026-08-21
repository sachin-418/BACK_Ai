const API_BASE = (globalThis as { __APP_API_BASE__?: string }).__APP_API_BASE__ || ''

export type AssessmentQuestion = {
  question_id: string
  text: string
  expected_information_gain?: number | null
}

export type AssessmentPrediction = {
  disease: string
  probability: number
  confidence: string
  supporting_symptoms: string[]
  explanation?: {
    method?: string
    matches?: number
    top_features?: Array<{ feature: string; contribution: number; direction: 'supports' | 'against' }>
    [key: string]: unknown
  }
}

export type AssessmentResult = {
  session_id: string
  is_emergency: boolean
  emergency_message?: string | null
  extracted_symptoms: {
    positive: string[]
    negative: string[]
  }
  predictions: AssessmentPrediction[]
  follow_up_question?: AssessmentQuestion | null
  disclaimer: string
  assessment_complete?: boolean
  questions_answered?: number
  questions_required?: number
}

export type FollowUpResult = {
  status: string
  message: string
  next_question: AssessmentQuestion | null
  extracted_symptoms?: { positive: string[]; negative: string[] }
  predictions?: AssessmentPrediction[]
  disclaimer?: string
  assessment_complete?: boolean
  questions_answered?: number
  questions_required?: number
}

export async function submitAssessment(text: string): Promise<AssessmentResult> {
  const response = await fetch(`${API_BASE}/api/v1/assessment`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ text }),
  })

  if (!response.ok) {
    const error = await response.text()
    throw new Error(error || 'Assessment request failed')
  }

  return response.json()
}

export async function submitFollowUp(
  sessionId: string,
  questionId: string,
  answer: string,
): Promise<FollowUpResult> {
  const response = await fetch(`${API_BASE}/api/v1/assessment/${sessionId}/followup`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ question_id: questionId, answer }),
  })

  if (!response.ok) {
    const error = await response.text()
    throw new Error(error || 'Follow-up request failed')
  }

  return response.json()
}
