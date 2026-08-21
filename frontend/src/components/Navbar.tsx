import { Link } from 'react-router-dom'
import { Activity, FileText, HeartPulse, Menu, Mic, ScanLine, X } from 'lucide-react'
import { useState } from 'react'

export default function Navbar() {
  const [open, setOpen] = useState(false)
  const links = [
    { to: '/assessment', label: 'Assessment', icon: Activity },
    { to: '/voice', label: 'Voice check', icon: Mic },
    { to: '/image-analysis', label: 'Image scan', icon: ScanLine },
    { to: '/history', label: 'History', icon: FileText },
  ]

  return (
    <nav className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 lg:px-8">
        <Link to="/" className="flex items-center gap-3" onClick={() => setOpen(false)}>
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-medical-700 text-white shadow-lg shadow-medical-700/20"><HeartPulse size={22} /></span>
          <span><span className="block text-sm font-bold tracking-tight text-slate-900">Carewise</span><span className="block text-[11px] font-medium text-slate-500">AI health companion</span></span>
        </Link>
        <button type="button" className="rounded-lg p-2 text-slate-600 lg:hidden" onClick={() => setOpen(!open)} aria-label="Toggle navigation">{open ? <X size={22} /> : <Menu size={22} />}</button>
        <div className={`${open ? 'flex' : 'hidden'} absolute left-0 right-0 top-full flex-col gap-2 border-b border-slate-200 bg-white p-5 lg:static lg:flex lg:flex-row lg:items-center lg:border-0 lg:bg-transparent lg:p-0`}>
          {links.map(({ to, label, icon: Icon }) => <Link key={to} to={to} onClick={() => setOpen(false)} className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-semibold text-slate-600 transition hover:bg-medical-50 hover:text-medical-800"><Icon size={17} /> {label}</Link>)}
          <Link to="/about" onClick={() => setOpen(false)} className="px-3 py-2 text-sm font-semibold text-slate-500 hover:text-slate-900">About</Link>
          <Link to="/assessment" onClick={() => setOpen(false)} className="btn-primary ml-0 lg:ml-2">Start assessment <Activity size={17} /></Link>
        </div>
      </div>
    </nav>
  )
}