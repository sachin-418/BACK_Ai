import { ImagePlus, UploadCloud, ShieldCheck, LoaderCircle, AlertCircle } from 'lucide-react'
import { useState } from 'react'
import { submitImage, type ImageResult } from '../services/imageApi'

export default function ImageAnalysisPage() {
  const [fileName, setFileName] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState('')
  const [result, setResult] = useState<ImageResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleFile = (selected: File | undefined) => {
    if (!selected) return
    if (selected.size > 10 * 1024 * 1024) { setError('Please choose an image smaller than 10 MB.'); return }
    setFile(selected); setFileName(selected.name); setPreview(URL.createObjectURL(selected)); setResult(null); setError(null)
  }

  const analyze = async () => {
    if (!file) return
    setLoading(true); setError(null)
    try { setResult(await submitImage(file)) } catch (err) { setError(err instanceof Error ? err.message : 'Image analysis failed.') } finally { setLoading(false) }
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-12 lg:px-8"><div className="max-w-2xl"><p className="eyebrow">Image analysis</p><h1 className="mt-3 text-4xl font-bold tracking-tight text-slate-950">Add a photo for a visual check.</h1><p className="mt-4 text-lg leading-8 text-slate-600">Upload a clear image when a visible skin concern or health finding is part of your story.</p></div><section className="card mt-10 max-w-3xl"><label htmlFor="health-image" className="flex min-h-80 cursor-pointer flex-col items-center justify-center overflow-hidden rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50 px-6 text-center transition hover:border-medical-500 hover:bg-medical-50">{preview ? <img src={preview} alt="Selected health image preview" className="max-h-64 max-w-full rounded-xl object-contain" /> : <><span className="flex h-16 w-16 items-center justify-center rounded-2xl bg-white text-medical-700 shadow-sm"><ImagePlus size={30} /></span><h2 className="mt-5 text-xl font-bold text-slate-900">Choose an image to begin</h2><p className="mt-2 text-sm text-slate-500">PNG, JPG, or WEBP · Maximum 10 MB</p><span className="mt-6 inline-flex items-center gap-2 rounded-xl bg-medical-700 px-4 py-2.5 text-sm font-bold text-white"><UploadCloud size={17} /> Browse files</span></>}<input id="health-image" type="file" accept="image/png,image/jpeg,image/webp" className="sr-only" onChange={(event) => handleFile(event.target.files?.[0])} /></label>{fileName && <p className="mt-3 text-sm text-slate-500">Selected: {fileName}</p>}<div className="mt-5 flex gap-3 rounded-xl bg-amber-50 p-4 text-sm leading-6 text-amber-900"><ShieldCheck className="mt-0.5 shrink-0" size={18} /><p>Images can support a preliminary review, but they cannot replace an in-person clinician or urgent care.</p></div>{error && <p className="mt-4 flex gap-2 rounded-lg bg-red-50 p-3 text-sm text-red-700"><AlertCircle size={17} />{error}</p>}{file && <button type="button" onClick={analyze} disabled={loading} className="btn-primary mt-5 disabled:bg-slate-300">{loading ? <LoaderCircle size={17} className="animate-spin" /> : <ImagePlus size={17} />} {loading ? 'Analyzing image...' : 'Analyze image'}</button>}{result && <div className="mt-6 rounded-xl border border-sky-200 bg-sky-50 p-5"><p className="text-xs font-bold uppercase tracking-wider text-sky-700">Preliminary result</p><h2 className="mt-2 text-2xl font-bold text-slate-900">{result.prediction?.class || 'Unable to classify'}</h2><p className="mt-1 text-sm text-slate-600">Confidence: {typeof result.prediction?.probability === 'number' ? `${Math.round(result.prediction.probability * 100)}%` : result.prediction?.confidence || 'Not available'}</p>{result.recommendation && <p className="mt-4 text-sm leading-6 text-slate-700">{result.recommendation}</p>}{result.disclaimer && <p className="mt-4 border-t border-sky-200 pt-3 text-xs leading-5 text-sky-800">{result.disclaimer}</p>}</div>}</section></div>
  )
}