import type { AssessmentResult } from './assessmentApi'

export type VoiceTranscriptionResult = AssessmentResult & { transcript: string }

export async function transcribeVoice(audio: Blob, fileName = 'recording.webm'): Promise<VoiceTranscriptionResult> {
	const formData = new FormData()
	formData.append('audio', audio, fileName)

	const response = await fetch('/api/v1/voice', { method: 'POST', body: formData })
	if (!response.ok) throw new Error((await response.text()) || 'Voice assessment failed')
	return response.json()
}
