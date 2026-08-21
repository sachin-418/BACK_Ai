import { useMemo, useState } from 'react'
import { Activity, ArrowRight, CheckCircle2, Clock3, RotateCcw, ShieldAlert } from 'lucide-react'
import FollowUpQuestion from '../components/FollowUpQuestion'
import PredictionCard from '../components/PredictionCard'
import SymptomChips from '../components/SymptomChips'
import { submitAssessment, submitFollowUp, type AssessmentResult } from '../services/assessmentApi'

const EMPTY_RESULT: AssessmentResult | null = null

export default function AssessmentPage() {
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(false)
  const [submittingFollowUp, setSubmittingFollowUp] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<AssessmentResult | null>(EMPTY_RESULT)

  const canSubmit = text.trim().length >= 3 && !loading

  const handleSubmit = async () => {
    setLoading(true)
    setError(null)

    try {
      const response = await submitAssessment(text)
      setResult(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to submit assessment.')
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  const handleFollowUpAnswer = async (answer: string) => {
    if (!result?.follow_up_question || !result.session_id) return

    setSubmittingFollowUp(true)
    setError(null)

    try {
      const response = await submitFollowUp(result.session_id, result.follow_up_question.question_id, answer)
      setResult((current) => current ? {
        ...current,
        extracted_symptoms: response.extracted_symptoms || current.extracted_symptoms,
        predictions: response.predictions || current.predictions,
        follow_up_question: response.next_question,
        disclaimer: response.disclaimer || current.disclaimer,
        assessment_complete: response.assessment_complete,
        questions_answered: response.questions_answered,
        questions_required: response.questions_required,
      } : current)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to submit follow-up answer.')
    } finally {
      setSubmittingFollowUp(false)
    }
  }

  const extractedPositive = useMemo(() => result?.extracted_symptoms?.positive ?? [], [result])
  const extractedNegative = useMemo(() => result?.extracted_symptoms?.negative ?? [], [result])
  const quickStarts = [
    'Fever, headache and body aches',
    'Cough, wheezing and shortness of breath',
    'Stomach pain, nausea and diarrhea',
  ]

  return (
    <div className="mx-auto max-w-7xl px-5 py-10 lg:px-8">
      <div className="mb-10 flex flex-col justify-between gap-5 lg:flex-row lg:items-end">
        <div><p className="eyebrow">Personal health check-in</p><h1 className="mt-3 text-4xl font-bold tracking-tight text-slate-950">What are you feeling today?</h1><p className="mt-3 max-w-2xl text-lg text-slate-600">Start with the symptoms that concern you most. Clear, everyday language works best.</p></div>
        <div className="flex items-center gap-2 self-start rounded-full border border-emerald-200 bg-emerald-50 px-4 py-2 text-sm font-semibold text-emerald-800 lg:self-auto"><span className="h-2 w-2 rounded-full bg-emerald-500" /> Private session</div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.35fr,0.65fr]">
        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm lg:p-8">
          <div className="flex items-start justify-between gap-4"><div><p className="text-sm font-bold text-medical-700">Step 1 of 2</p><h2 className="mt-2 text-2xl font-bold text-slate-900">Describe your symptoms</h2></div><span className="flex h-10 w-10 items-center justify-center rounded-xl bg-medical-50 text-medical-700"><Activity size={21} /></span></div>
          <label htmlFor="symptom-text" className="sr-only">Describe your symptoms</label>
          <textarea
            id="symptom-text"
            value={text}
            onChange={(event) => setText(event.target.value)}
            rows={8}
            className="mt-6 w-full rounded-2xl border border-slate-300 bg-slate-50 px-5 py-4 text-base leading-7 text-slate-800 outline-none transition placeholder:text-slate-400 focus:border-medical-500 focus:bg-white focus:ring-4 focus:ring-medical-50"
            placeholder="Example: I have a fever and cough for 2 days, mild chest pain, and feel fatigued."
          />
          <div className="mt-4"><p className="text-xs font-bold uppercase tracking-wider text-slate-400">Try a starting point</p><div className="mt-3 flex flex-wrap gap-2">{quickStarts.map((item) => <button key={item} type="button" onClick={() => setText(item)} className="rounded-full border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-600 transition hover:border-medical-400 hover:bg-medical-50 hover:text-medical-800">{item}</button>)}</div></div>
          <div className="mt-7 flex flex-col gap-3 border-t border-slate-100 pt-5 sm:flex-row sm:items-center sm:justify-between">
            <span className="flex items-center gap-2 text-sm text-slate-500"><Clock3 size={16} /> {text.trim().length} characters</span>
            <button
              type="button"
              disabled={!canSubmit}
              onClick={handleSubmit}
              className="btn-primary disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              {loading ? 'Analyzing...' : 'Analyze symptoms'} <ArrowRight size={17} />
            </button>
          </div>

          {error && (
            <div className="mt-5 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              {error}
            </div>
          )}
        </div>

        <div className="rounded-3xl bg-[#173c49] p-6 text-white shadow-xl shadow-[#173c49]/15 lg:p-7">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/10"><ShieldAlert size={22} /></div><h2 className="mt-5 text-xl font-bold">Your safety matters</h2><p className="mt-3 text-sm leading-6 text-slate-200">We check for urgent signals before showing routine suggestions.</p>
          <div className="mt-6 space-y-3 border-t border-white/15 pt-5 text-sm text-slate-200"><p className="flex gap-2"><CheckCircle2 size={17} className="shrink-0 text-[#f4c95d]" /> Emergency symptoms are flagged</p><p className="flex gap-2"><CheckCircle2 size={17} className="shrink-0 text-[#f4c95d]" /> Results are preliminary guidance</p><p className="flex gap-2"><CheckCircle2 size={17} className="shrink-0 text-[#f4c95d]" /> A clinician should confirm concerns</p></div>
        </div>
      </div>

      {result && (
        <div className="mt-10 space-y-8">
          <div className="flex items-center justify-between"><div><p className="eyebrow">{result.predictions.length ? 'Your results' : 'Interview in progress'}</p><h2 className="mt-2 text-3xl font-bold tracking-tight text-slate-950">{result.predictions.length ? 'Assessment snapshot' : 'A few more details'}</h2></div><button type="button" onClick={() => { setResult(null); setText(''); setError(null) }} className="inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-semibold text-slate-500 hover:bg-white hover:text-slate-900"><RotateCcw size={16} /> Start over</button></div>
          {!result.predictions.length && (
            <div className="rounded-2xl border border-medical-100 bg-medical-50 p-5">
              <div className="flex items-center justify-between text-sm font-semibold text-medical-900"><span>Clinical interview progress</span><span>{result.questions_answered ?? 0} / {result.questions_required ?? 5} answered</span></div>
              <div className="mt-3 h-2 overflow-hidden rounded-full bg-white"><div className="h-full rounded-full bg-medical-700 transition-all" style={{ width: `${Math.min(100, ((result.questions_answered ?? 0) / (result.questions_required ?? 5)) * 100)}%` }} /></div>
              <p className="mt-3 text-sm leading-6 text-medical-800">The assistant is gathering context before showing possible conditions. Your answers determine which questions come next.</p>
            </div>
          )}
          {result.is_emergency && result.emergency_message ? (
            <div className="rounded-2xl border border-red-300 bg-red-50 p-5 text-red-800 shadow-sm">
              <h2 className="text-xl font-bold">Emergency alert</h2>
              <p className="mt-2 text-base">{result.emergency_message}</p>
            </div>
          ) : result.predictions.length > 0 ? (
            <>
              <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                <h2 className="mb-4 text-xl font-semibold text-slate-800">Extracted symptoms</h2>
                <div className="space-y-4">
                  <div>
                    <p className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">Positive</p>
                    <SymptomChips symptoms={extractedPositive} tone="positive" />
                  </div>
                  <div>
                    <p className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">Negative</p>
                    <SymptomChips symptoms={extractedNegative} tone="negative" />
                  </div>
                </div>
              </section>

              <section className="space-y-4">
                <h2 className="text-xl font-semibold text-slate-800">Predicted conditions</h2>
                {result.predictions.length ? (
                  result.predictions.map((prediction) => (
                    <PredictionCard
                      key={prediction.disease}
                      disease={prediction.disease}
                      probability={prediction.probability}
                      confidence={prediction.confidence}
                      supportingSymptoms={prediction.supporting_symptoms}
                      explanation={prediction.explanation}
                    />
                  ))
                ) : (
                  <div className="rounded-xl border border-slate-200 bg-white p-5 text-slate-600">
                    No disease prediction was available for the submitted symptoms.
                  </div>
                )}
              </section>
            </>
          ) : null}

          {result.follow_up_question && (
            <FollowUpQuestion
              question={result.follow_up_question}
              onAnswer={handleFollowUpAnswer}
              loading={submittingFollowUp}
            />
          )}

          {result.predictions.length > 0 && result.disclaimer && (
            <div className="rounded-xl border border-sky-100 bg-sky-50 px-4 py-3 text-sm text-sky-800">
              {result.disclaimer}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
