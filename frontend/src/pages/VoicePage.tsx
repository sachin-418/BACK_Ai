import { Mic, MicOff, ArrowRight, ShieldCheck, Send, AlertCircle, LoaderCircle } from 'lucide-react'
import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { transcribeVoice } from '../services/voiceApi'
import { submitAssessment } from '../services/assessmentApi'
import type { AssessmentResult } from '../services/assessmentApi'
import { submitFollowUp } from '../services/assessmentApi'
import FollowUpQuestion from '../components/FollowUpQuestion'
import PredictionCard from '../components/PredictionCard'
import SymptomChips from '../components/SymptomChips'

type SpeechRecognitionEventLike = Event & {
  results: { length: number; [index: number]: { isFinal: boolean; [index: number]: { transcript: string } } }
  resultIndex: number
}

type SpeechRecognitionLike = {
  continuous: boolean
  interimResults: boolean
  lang: string
  onresult: ((event: SpeechRecognitionEventLike) => void) | null
  onerror: (() => void) | null
  start: () => void
  stop: () => void
}

type SpeechRecognitionConstructor = new () => SpeechRecognitionLike

type SpeechWindow = Window & {
  SpeechRecognition?: SpeechRecognitionConstructor
  webkitSpeechRecognition?: SpeechRecognitionConstructor
}

export default function VoicePage() {
  const [recording, setRecording] = useState(false)
  const [note, setNote] = useState('')
  const [result, setResult] = useState<AssessmentResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [followUpLoading, setFollowUpLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const recorder = useRef<MediaRecorder | null>(null)
  const chunks = useRef<Blob[]>([])
  const recognition = useRef<SpeechRecognitionLike | null>(null)
  const finalTranscript = useRef('')

  const toggleRecording = async () => {
    if (recording && recorder.current) {
      recognition.current?.stop()
      recorder.current.stop()
      setRecording(false)
      return
    }

    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      setError('Audio recording is not supported in this browser. Please use the symptom assessment form instead.')
      return
    }

    try {
      setError(null)
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      chunks.current = []
      finalTranscript.current = ''

      const speechWindow = window as SpeechWindow
      const Recognition = speechWindow.SpeechRecognition || speechWindow.webkitSpeechRecognition
      if (Recognition) {
        const speech = new Recognition()
        speech.continuous = true
        speech.interimResults = true
        speech.lang = 'en-US'
        speech.onresult = (event) => {
          let interimTranscript = ''
          for (let index = event.resultIndex; index < event.results.length; index += 1) {
            const result = event.results[index]
            const phrase = result[0].transcript
            if (result.isFinal) {
              finalTranscript.current += `${phrase.trim()} `
            } else {
              interimTranscript += phrase
            }
          }
          setNote(`${finalTranscript.current}${interimTranscript}`.trim())
        }
        speech.onerror = () => setError('Speech recognition could not hear that clearly. You can correct the text or try again.')
        recognition.current = speech
        speech.start()
      }

      const mediaRecorder = new MediaRecorder(stream)
      recorder.current = mediaRecorder
      mediaRecorder.ondataavailable = (event) => { if (event.data.size) chunks.current.push(event.data) }
      mediaRecorder.onstop = async () => {
        stream.getTracks().forEach((track) => track.stop())
        const blob = new Blob(chunks.current, { type: mediaRecorder.mimeType || 'audio/webm' })
        setLoading(true)
        try {
          if (!finalTranscript.current.trim()) {
            const transcription = await transcribeVoice(blob)
            finalTranscript.current = transcription.transcript
            setNote(transcription.transcript)
          } else {
            setNote(finalTranscript.current.trim())
          }
          setResult(null)
        } catch (err) { setError(err instanceof Error ? err.message : 'Voice transcription failed.') } finally { setLoading(false) }
      }
      mediaRecorder.start()
      setRecording(true)
    } catch {
      setError('Microphone permission was denied or unavailable.')
    }
  }

  const submitNote = async () => {
    if (!note.trim()) return
    setLoading(true)
    setError(null)
    try {
      setResult(await submitAssessment(note))
    } catch (err) { setError(err instanceof Error ? err.message : 'Voice assessment failed.') } finally { setLoading(false) }
  }

  const answerFollowUp = async (answer: string) => {
    if (!result?.session_id || !result.follow_up_question) return
    setFollowUpLoading(true)
    setError(null)
    try {
      const response = await submitFollowUp(result.session_id, result.follow_up_question.question_id, answer)
      setResult((current) => current ? {
        ...current,
        extracted_symptoms: response.extracted_symptoms || current.extracted_symptoms,
        predictions: response.predictions || current.predictions,
        follow_up_question: response.next_question,
        disclaimer: response.disclaimer || current.disclaimer,
      } : current)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to submit follow-up answer.')
    } finally {
      setFollowUpLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-12 lg:px-8">
      <div className="max-w-2xl"><p className="eyebrow">Voice check-in</p><h1 className="mt-3 text-4xl font-bold tracking-tight text-slate-950">Tell us what is going on.</h1><p className="mt-4 text-lg leading-8 text-slate-600">Use your voice to capture the details that are easiest to say out loud. You can also type a note below.</p></div>
      <div className="mt-10 grid gap-6 lg:grid-cols-[0.9fr,1.1fr]">
        <section className="rounded-2xl bg-[#173c49] p-8 text-white shadow-xl"><p className="text-sm font-semibold text-[#f4c95d]">Audio input</p><div className="flex min-h-64 flex-col items-center justify-center text-center"><button type="button" onClick={toggleRecording} disabled={loading} className={`flex h-24 w-24 items-center justify-center rounded-full transition ${recording ? 'bg-red-500 shadow-lg shadow-red-500/30' : 'bg-white text-[#173c49] hover:scale-105'} disabled:opacity-60`} aria-label={recording ? 'Stop recording' : 'Start recording'}>{recording ? <MicOff size={34} /> : loading ? <LoaderCircle size={34} className="animate-spin" /> : <Mic size={34} />}</button><p className="mt-6 text-xl font-bold">{recording ? 'Listening to your words...' : loading ? 'Preparing transcript...' : 'Tap to start'}</p><p className="mt-2 text-sm text-slate-300">{recording ? 'Your speech appears in the text bar while you talk.' : 'Allow microphone access and speak naturally.'}</p></div></section>
        <section className="card"><div className="flex items-center justify-between"><div><h2 className="text-xl font-bold text-slate-900">Review your transcript</h2><p className="mt-1 text-sm text-slate-500">Correct anything before sending it for assessment.</p></div><span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-700">Private session</span></div><textarea value={note} onChange={(event) => setNote(event.target.value)} rows={8} className="mt-5 w-full rounded-xl border border-slate-300 bg-slate-50 p-4 text-slate-800 outline-none transition focus:border-medical-500 focus:bg-white" placeholder="Your recorded speech will appear here..."></textarea><div className="mt-5 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between"><p className="flex items-center gap-2 text-sm text-slate-500"><ShieldCheck size={16} className="text-emerald-700" /> Nothing is sent until you click Send note.</p><div className="flex gap-2"><button type="button" onClick={submitNote} disabled={!note.trim() || loading} className="btn-primary disabled:bg-slate-300"><Send size={17} /> {loading ? 'Sending...' : 'Send note'}</button><Link to="/assessment" className="inline-flex items-center gap-2 rounded-xl border border-slate-300 px-4 py-3 text-sm font-semibold text-slate-700">Open form <ArrowRight size={17} /></Link></div></div>{error && <p className="mt-4 flex gap-2 rounded-lg bg-red-50 p-3 text-sm text-red-700"><AlertCircle size={17} />{error}</p>}{result?.follow_up_question && <div className="mt-6"><FollowUpQuestion question={result.follow_up_question} onAnswer={answerFollowUp} loading={followUpLoading} /></div>}</section>
      </div>

      {result && result.predictions.length > 0 && (
        <section className="mt-10 space-y-8">
          <div><p className="eyebrow">Voice assessment results</p><h2 className="mt-2 text-3xl font-bold tracking-tight text-slate-950">Your assessment snapshot</h2><p className="mt-3 text-slate-600">These results use your reviewed transcript and follow-up answers.</p></div>
          <section className="card"><h2 className="mb-4 text-xl font-semibold text-slate-800">Extracted symptoms</h2><div className="space-y-4"><div><p className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">Positive</p><SymptomChips symptoms={result.extracted_symptoms?.positive ?? []} tone="positive" /></div><div><p className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">Negative</p><SymptomChips symptoms={result.extracted_symptoms?.negative ?? []} tone="negative" /></div></div></section>
          <section className="space-y-4"><h2 className="text-xl font-semibold text-slate-800">Predicted conditions and explanation</h2>{result.predictions.map((prediction) => <PredictionCard key={prediction.disease} disease={prediction.disease} probability={prediction.probability} confidence={prediction.confidence} supportingSymptoms={prediction.supporting_symptoms} explanation={prediction.explanation} />)}</section>
          {result.disclaimer && <div className="rounded-xl border border-sky-100 bg-sky-50 px-4 py-3 text-sm text-sky-800">{result.disclaimer}</div>}
        </section>
      )}
    </div>
  )
}