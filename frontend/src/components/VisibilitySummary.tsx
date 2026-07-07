import type { TargetVisibilitySummary } from '../types/audit'

interface VisibilitySummaryProps {
  target: TargetVisibilitySummary
  businessName: string
}

export function VisibilitySummary({ target, businessName }: VisibilitySummaryProps) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
      <h3 className="text-lg font-semibold text-white">{businessName}</h3>
      <p className="mt-1 text-sm text-slate-400">Grid visibility summary</p>
      <dl className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
        <div>
          <dt className="text-xs uppercase tracking-wide text-slate-500">Avg rank</dt>
          <dd className="text-2xl font-bold text-white">{target.average_rank.toFixed(1)}</dd>
        </div>
        <div>
          <dt className="text-xs uppercase tracking-wide text-slate-500">Local pack</dt>
          <dd className="text-2xl font-bold text-emerald-400">
            {(target.local_pack_pct * 100).toFixed(0)}%
          </dd>
        </div>
        <div>
          <dt className="text-xs uppercase tracking-wide text-slate-500">Ranked cells</dt>
          <dd className="text-2xl font-bold text-white">
            {target.ranked_cells}/{target.total_cells}
          </dd>
        </div>
        <div>
          <dt className="text-xs uppercase tracking-wide text-slate-500">Best / worst</dt>
          <dd className="text-lg font-semibold text-white">
            {target.best_label ?? '—'} / {target.worst_label ?? '—'}
          </dd>
        </div>
      </dl>
    </div>
  )
}
