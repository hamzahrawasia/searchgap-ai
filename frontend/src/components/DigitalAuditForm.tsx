import type { FormEvent } from 'react'
import type { DigitalAuditRequest } from '../types/audit'

export const DEFAULT_DIGITAL_AUDIT_FORM: DigitalAuditRequest = {
  keyword: 'project management software',
  target_url: 'https://taskflow.example.com',
}

interface DigitalAuditFormProps {
  value: DigitalAuditRequest
  loading: boolean
  onChange: (value: DigitalAuditRequest) => void
  onSubmit: () => void
}

export function DigitalAuditForm({
  value,
  loading,
  onChange,
  onSubmit,
}: DigitalAuditFormProps) {
  const update = <K extends keyof DigitalAuditRequest>(
    key: K,
    fieldValue: DigitalAuditRequest[K],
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
      <h2 className="mb-4 text-lg font-semibold text-white">Run Digital Audit</h2>
      <div className="grid gap-4">
        <label className="block">
          <span className="mb-1 block text-sm text-slate-400">Keyword</span>
          <input
            required
            value={value.keyword}
            onChange={(e) => update('keyword', e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white outline-none focus:ring-2 focus:ring-sky-500/50"
            placeholder="project management software"
          />
        </label>
        <label className="block">
          <span className="mb-1 block text-sm text-slate-400">Target website URL</span>
          <input
            required
            type="url"
            value={value.target_url}
            onChange={(e) => update('target_url', e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 font-mono text-sm text-white outline-none focus:ring-2 focus:ring-sky-500/50"
            placeholder="https://example.com"
          />
        </label>
      </div>
      <button
        type="submit"
        disabled={loading}
        className="mt-6 w-full rounded-xl bg-sky-500 px-4 py-3 font-semibold text-slate-950 transition hover:bg-sky-400 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {loading ? 'Running audit…' : 'Run audit'}
      </button>
    </form>
  )
}
