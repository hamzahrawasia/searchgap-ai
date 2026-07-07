import type { AuditMode } from '../types/audit'

interface ModeToggleProps {
  mode: AuditMode
  onChange: (mode: AuditMode) => void
}

export function ModeToggle({ mode, onChange }: ModeToggleProps) {
  return (
    <div className="inline-flex rounded-xl border border-slate-700 bg-slate-900/80 p-1">
      <button
        type="button"
        onClick={() => onChange('local_physical')}
        className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
          mode === 'local_physical'
            ? 'bg-emerald-500 text-slate-950'
            : 'text-slate-300 hover:text-white'
        }`}
      >
        Local Storefront
      </button>
      <button
        type="button"
        onClick={() => onChange('digital_online')}
        className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
          mode === 'digital_online'
            ? 'bg-sky-500 text-slate-950'
            : 'text-slate-300 hover:text-white'
        }`}
      >
        Online Website
      </button>
    </div>
  )
}
