import type { FormEvent } from 'react'
import type { LocalAuditRequest } from '../types/audit'

export const DEFAULT_LOCAL_AUDIT_FORM: LocalAuditRequest = {
  keyword: 'plumber',
  center_lat: 40.758,
  center_lng: -73.9855,
  target_place_id: 'ChIJjoes_plumbing',
  spacing_km: 1.0,
  grid_size: 3,
}

interface LocalAuditFormProps {
  value: LocalAuditRequest
  loading: boolean
  onChange: (value: LocalAuditRequest) => void
  onSubmit: () => void
}

export function LocalAuditForm({
  value,
  loading,
  onChange,
  onSubmit,
}: LocalAuditFormProps) {
  const update = <K extends keyof LocalAuditRequest>(
    key: K,
    fieldValue: LocalAuditRequest[K],
  ) => {
    onChange({ ...value, [key]: fieldValue })
  }

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault()
    onSubmit()
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 shadow-xl"
    >
      <h2 className="mb-4 text-lg font-semibold text-white">Run Local Audit</h2>
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block sm:col-span-2">
          <span className="mb-1 block text-sm text-slate-400">Keyword</span>
          <input
            required
            value={value.keyword}
            onChange={(e) => update('keyword', e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white outline-none ring-emerald-500/0 focus:ring-2"
            placeholder="emergency plumber"
          />
        </label>
        <label className="block">
          <span className="mb-1 block text-sm text-slate-400">Center latitude</span>
          <input
            required
            type="number"
            step="any"
            value={value.center_lat}
            onChange={(e) => update('center_lat', Number(e.target.value))}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white outline-none focus:ring-2 focus:ring-emerald-500/50"
          />
        </label>
        <label className="block">
          <span className="mb-1 block text-sm text-slate-400">Center longitude</span>
          <input
            required
            type="number"
            step="any"
            value={value.center_lng}
            onChange={(e) => update('center_lng', Number(e.target.value))}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white outline-none focus:ring-2 focus:ring-emerald-500/50"
          />
        </label>
        <label className="block sm:col-span-2">
          <span className="mb-1 block text-sm text-slate-400">Target Google Place ID</span>
          <input
            required
            value={value.target_place_id}
            onChange={(e) => update('target_place_id', e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 font-mono text-sm text-white outline-none focus:ring-2 focus:ring-emerald-500/50"
            placeholder="ChIJ..."
          />
        </label>
        <label className="block sm:col-span-2">
          <span className="mb-1 block text-sm text-slate-400">
            Target title (optional fallback)
          </span>
          <input
            value={value.target_title ?? ''}
            onChange={(e) => update('target_title', e.target.value || null)}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white outline-none focus:ring-2 focus:ring-emerald-500/50"
          />
        </label>
      </div>
      <button
        type="submit"
        disabled={loading}
        className="mt-6 w-full rounded-xl bg-emerald-500 px-4 py-3 font-semibold text-slate-950 transition hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {loading ? 'Running audit…' : 'Run audit'}
      </button>
    </form>
  )
}
