import { useState } from 'react'

type FollowUpQuestionProps = {
  question: {
    question_id: string
    text: string
    expected_information_gain?: number | null
  }
  onAnswer: (answer: string) => void
  loading?: boolean
}

export default function FollowUpQuestion({ question, onAnswer, loading = false }: FollowUpQuestionProps) {
  const [answer, setAnswer] = useState('')

  const submitAnswer = () => {
    if (answer.trim()) onAnswer(answer.trim())
  }

  return (
    <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
      <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-amber-700">Follow-up question</p>
      <p className="mb-4 text-lg font-medium text-slate-800">{question.text}</p>
      <div className="mb-2 text-sm text-slate-600">
        Expected information gain: {typeof question.expected_information_gain === 'number' ? question.expected_information_gain.toFixed(2) : 'N/A'}
      </div>
      <input value={answer} onChange={(event) => setAnswer(event.target.value)} placeholder="Type your answer..." className="w-full rounded-lg border border-amber-300 bg-white px-3 py-2 text-sm text-slate-800 outline-none focus:border-amber-500" />
      <div className="mt-3 flex flex-wrap gap-3">
        <button
          type="button"
          disabled={loading}
          onClick={() => onAnswer('yes')}
          className="rounded-lg bg-emerald-600 px-4 py-2 font-medium text-white transition hover:bg-emerald-700 disabled:opacity-60"
        >
          Yes
        </button>
        <button
          type="button"
          disabled={loading}
          onClick={() => onAnswer('no')}
          className="rounded-lg bg-slate-200 px-4 py-2 font-medium text-slate-700 transition hover:bg-slate-300 disabled:opacity-60"
        >
          No
        </button>
        <button type="button" disabled={loading || !answer.trim()} onClick={submitAnswer} className="rounded-lg bg-amber-600 px-4 py-2 font-medium text-white transition hover:bg-amber-700 disabled:opacity-60">Submit answer</button>
      </div>
    </div>
  )
}
