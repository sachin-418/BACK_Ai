import { ArrowRight, ClipboardCheck, ShieldCheck, Sparkles, Stethoscope } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function LandingPage() {
  return (
    <div className="overflow-hidden">
      <section className="bg-[#e9f5f3]">
        <div className="mx-auto grid max-w-7xl gap-12 px-5 py-16 lg:grid-cols-[1.05fr,0.95fr] lg:items-center lg:px-8 lg:py-24">
          <div>
            <p className="eyebrow">A calmer first step</p>
            <h1 className="mt-5 max-w-2xl text-5xl font-bold leading-[1.05] tracking-tight text-slate-950 sm:text-6xl">Understand what your symptoms may be telling you.</h1>
            <p className="mt-6 max-w-xl text-lg leading-8 text-slate-600">Carewise turns your symptom story into clear, preliminary guidance with safety checks, useful follow-up questions, and an easy-to-read summary.</p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Link to="/assessment" className="btn-primary">Begin an assessment <ArrowRight size={18} /></Link>
              <Link to="/about" className="inline-flex items-center justify-center rounded-xl border border-slate-300 bg-white px-5 py-3 font-semibold text-slate-700 transition hover:border-medical-500 hover:text-medical-800">How it works</Link>
            </div>
            <div className="mt-8 flex flex-wrap gap-x-6 gap-y-3 text-sm font-medium text-slate-600">
              <span className="flex items-center gap-2"><ShieldCheck size={17} className="text-emerald-700" /> Safety-first triage</span>
              <span className="flex items-center gap-2"><Sparkles size={17} className="text-amber-600" /> Explainable results</span>
            </div>
          </div>

          <div className="relative rounded-[2rem] bg-[#173c49] p-7 text-white shadow-2xl shadow-[#173c49]/20 sm:p-9">
            <div className="absolute right-7 top-7 rounded-full bg-[#f4c95d] px-3 py-1 text-xs font-bold uppercase tracking-wider text-[#173c49]">Ready when you are</div>
            <div className="mt-14 flex h-16 w-16 items-center justify-center rounded-2xl bg-white/10"><Stethoscope size={32} /></div>
            <h2 className="mt-7 text-3xl font-bold tracking-tight">A short, focused check-in.</h2>
            <p className="mt-4 leading-7 text-slate-200">Share what you feel in your own words. The assistant extracts symptoms, checks for urgent warning signs, and shows the reasoning behind its suggestions.</p>
            <div className="mt-8 grid grid-cols-3 gap-3 border-t border-white/15 pt-6 text-center">
              <div><p className="text-2xl font-bold">01</p><p className="mt-1 text-xs text-slate-300">Describe</p></div>
              <div><p className="text-2xl font-bold">02</p><p className="mt-1 text-xs text-slate-300">Review</p></div>
              <div><p className="text-2xl font-bold">03</p><p className="mt-1 text-xs text-slate-300">Act</p></div>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-5 py-16 lg:px-8">
        <div className="max-w-xl"><p className="eyebrow">One place to start</p><h2 className="mt-3 text-3xl font-bold tracking-tight text-slate-900">Tools designed around your next decision.</h2></div>
        <div className="mt-8 grid gap-5 md:grid-cols-3">
          {[
            { icon: ClipboardCheck, title: 'Symptom assessment', body: 'Get a structured readout from a natural description of how you feel.', to: '/assessment', tone: 'bg-[#e5f4ef] text-emerald-800' },
            { icon: Sparkles, title: 'Voice check-in', body: 'Speak naturally when typing out symptoms is not convenient.', to: '/voice', tone: 'bg-[#fff3d9] text-amber-800' },
            { icon: ShieldCheck, title: 'Safety signals', body: 'Urgent warning signs are surfaced before routine suggestions.', to: '/about', tone: 'bg-[#e5eef7] text-sky-800' },
          ].map(({ icon: Icon, title, body, to, tone }) => (
            <Link key={title} to={to} className="group rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:shadow-lg">
              <span className={`flex h-11 w-11 items-center justify-center rounded-xl ${tone}`}><Icon size={22} /></span>
              <h3 className="mt-5 text-lg font-bold text-slate-900">{title}</h3>
              <p className="mt-2 text-sm leading-6 text-slate-600">{body}</p>
              <span className="mt-5 inline-flex items-center gap-2 text-sm font-bold text-medical-700">Explore <ArrowRight size={16} className="transition group-hover:translate-x-1" /></span>
            </Link>
          ))}
        </div>
      </section>
    </div>
  )
}