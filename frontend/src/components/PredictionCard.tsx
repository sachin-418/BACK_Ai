type PredictionCardProps = {
  disease: string
  probability: number
  confidence: string
  supportingSymptoms: string[]
  explanation?: {
    method?: string
    matches?: number
    top_features?: Array<{ feature: string; contribution: number; direction: 'supports' | 'against' }>
  }
}

export default function PredictionCard({ disease, probability, confidence, supportingSymptoms, explanation }: PredictionCardProps) {
  const percent = Math.round(probability * 100)
  const features = explanation?.top_features ?? []
  const maxContribution = Math.max(...features.map((feature) => Math.abs(feature.contribution)), 1)

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-3 flex items-center justify-between gap-3">
        <h3 className="text-xl font-semibold text-slate-800">{disease}</h3>
        <span className="rounded-full bg-sky-100 px-2.5 py-1 text-xs font-semibold uppercase tracking-wide text-sky-700">
          {confidence}
        </span>
      </div>

      <div className="mb-3">
        <div className="mb-1 flex items-center justify-between text-sm text-slate-600">
          <span>Confidence</span>
          <span>{percent}%</span>
        </div>
        <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-200">
          <div className="h-full rounded-full bg-gradient-to-r from-emerald-500 to-sky-500" style={{ width: `${Math.max(percent, 6)}%` }} />
        </div>
      </div>

      <div>
        <p className="mb-2 text-sm font-medium text-slate-700">Supporting symptoms</p>
        {supportingSymptoms.length ? (
          <div className="flex flex-wrap gap-2">
            {supportingSymptoms.map((symptom) => (
              <span key={symptom} className="rounded-full bg-slate-100 px-2.5 py-1 text-xs text-slate-600">
                {symptom}
              </span>
            ))}
          </div>
        ) : (
          <p className="text-sm text-slate-500">No specific supporting symptoms were identified.</p>
        )}
      </div>

      {features.length > 0 && (
        <div className="mt-5 border-t border-slate-100 pt-4">
          <div className="mb-3 flex items-center justify-between gap-3">
            <p className="text-sm font-semibold text-slate-700">Why this appears</p>
            <span className="text-[11px] font-semibold uppercase tracking-wide text-slate-400">{explanation?.method === 'xgboost' ? 'Model features' : 'Symptom evidence'}</span>
          </div>
          <div className="space-y-2.5">
            {features.map((feature) => {
              const width = Math.max(12, Math.round((Math.abs(feature.contribution) / maxContribution) * 100))
              const supports = feature.direction === 'supports'
              return (
                <div key={feature.feature} className="grid grid-cols-[minmax(100px,1fr),2fr,42px] items-center gap-3 text-xs">
                  <span className="truncate font-medium text-slate-600">{feature.feature.replace(/_/g, ' ')}</span>
                  <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                    <div className={`h-full rounded-full ${supports ? 'bg-emerald-500' : 'bg-rose-400'}`} style={{ width: `${width}%` }} />
                  </div>
                  <span className={`text-right font-bold ${supports ? 'text-emerald-700' : 'text-rose-600'}`}>{supports ? '+' : '-'}{Math.abs(feature.contribution).toFixed(1)}</span>
                </div>
              )
            })}
          </div>
          <p className="mt-3 text-[11px] leading-5 text-slate-400">Green bars support the condition; red bars count against it. This is an explanation aid, not a clinical measurement.</p>
        </div>
      )}
    </div>
  )
}
