import type { PageCrawlReport } from '../types/audit'

interface CrawlSummaryProps {
  report: PageCrawlReport
}

function PageRow({
  label,
  page,
}: {
  label: string
  page: PageCrawlReport['target']
}) {
  return (
    <li className="rounded-lg bg-slate-950/60 px-4 py-3 text-sm">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="font-medium text-white">{label}</span>
        {page.error ? (
          <span className="text-rose-300">Failed</span>
        ) : (
          <span className="text-slate-400">
            {page.headings.length} headings · {page.word_count} words
          </span>
        )}
      </div>
      <p className="mt-1 truncate font-mono text-xs text-slate-500">{page.url}</p>
      {page.error && <p className="mt-2 text-rose-200">{page.error}</p>}
    </li>
  )
}

export function CrawlSummary({ report }: CrawlSummaryProps) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
      <h3 className="mb-4 text-lg font-semibold text-white">Crawl summary</h3>
      <ul className="space-y-3">
        <PageRow label={report.target.title || 'Target page'} page={report.target} />
        {report.competitors.map((page) => (
          <PageRow key={page.url} label={page.title || page.url} page={page} />
        ))}
      </ul>
      {report.skipped.length > 0 && (
        <div className="mt-4 rounded-lg border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-sm text-amber-100">
          <p className="font-medium">Skipped crawls</p>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-amber-200/90">
            {report.skipped.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
