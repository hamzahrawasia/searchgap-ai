import type { DigitalAuditResponse } from '../types/audit'
import { ActionPlanList } from './ActionPlanList'
import { CrawlSummary } from './CrawlSummary'
import { SerpResultsTable } from './SerpResultsTable'

interface DigitalAuditResultsProps {
  result: DigitalAuditResponse
}

export function DigitalAuditResults({ result }: DigitalAuditResultsProps) {
  const { serp_report, crawl_report, synthesis, final_action_plan } = result

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
        <h3 className="text-lg font-semibold text-white">{synthesis.target_name}</h3>
        <p className="mt-1 font-mono text-sm text-slate-400">{synthesis.target_url}</p>
        <p className="mt-4 text-slate-300">{synthesis.summary}</p>
      </div>
      <SerpResultsTable report={serp_report} />
      <CrawlSummary report={crawl_report} />
      <ActionPlanList
        summary={synthesis.summary}
        gaps={synthesis.gaps_identified}
        items={final_action_plan}
      />
    </div>
  )
}
