import type { LocalAuditResponse } from '../types/audit'
import { ActionPlanList } from './ActionPlanList'
import { GridHeatmap } from './GridHeatmap'
import { VisibilitySummary } from './VisibilitySummary'

interface AuditResultsProps {
  result: LocalAuditResponse
}

export function AuditResults({ result }: AuditResultsProps) {
  const { analysis, synthesis, final_action_plan, target_profile, enrichment } = result

  return (
    <div className="space-y-6">
      <VisibilitySummary
        target={analysis.target}
        businessName={target_profile.name}
      />
      <GridHeatmap points={analysis.target.heatmap} />
      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
        <h3 className="mb-4 text-lg font-semibold text-white">Top competitors</h3>
        <ul className="space-y-3">
          {enrichment.enriched.map((competitor) => (
            <li
              key={competitor.profile.place_id}
              className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-slate-950/60 px-4 py-3 text-sm"
            >
              <span className="font-medium text-white">{competitor.profile.name}</span>
              <span className="text-slate-400">
                avg rank {competitor.grid.avg_rank.toFixed(1)} ·{' '}
                {competitor.profile.review_count ?? '?'} reviews ·{' '}
                {competitor.profile.rating ?? '?'} ★
              </span>
            </li>
          ))}
        </ul>
      </div>
      <ActionPlanList
        summary={synthesis.summary}
        gaps={synthesis.gaps_identified}
        items={final_action_plan}
      />
    </div>
  )
}
