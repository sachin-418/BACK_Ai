type SymptomChipsProps = {
  symptoms: string[]
  tone?: 'positive' | 'negative'
}

export default function SymptomChips({ symptoms, tone = 'positive' }: SymptomChipsProps) {
  if (!symptoms.length) return <p className="text-sm text-gray-500">None detected.</p>

  const color = tone === 'negative' ? 'bg-red-100 text-red-700' : 'bg-emerald-100 text-emerald-700'

  return (
    <div className="flex flex-wrap gap-2">
      {symptoms.map((symptom) => (
        <span key={symptom} className={`inline-flex rounded-full px-3 py-1 text-sm font-medium ${color}`}>
          {symptom}
        </span>
      ))}
    </div>
  )
}
