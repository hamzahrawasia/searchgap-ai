import type { SerpSearchReport } from '../types/audit'

interface SerpResultsTableProps {
  report: SerpSearchReport
}

export function SerpResultsTable({ report }: SerpResultsTableProps) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
      <div className="mb-4 flex flex-wrap items-end justify-between gap-2">
        <h3 className="text-lg font-semibold text-white">Organic SERP results</h3>
        {report.target_serp_position != null ? (
          <span className="text-sm text-sky-300">
            Target ranks #{report.target_serp_position}
          </span>
        ) : (
          <span className="text-sm text-amber-300">Target not in top results</span>
        )}
      </div>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[520px] text-left text-sm">
          <thead>
            <tr className="border-b border-slate-700 text-slate-400">
              <th className="px-3 py-2 font-medium">#</th>
              <th className="px-3 py-2 font-medium">Result</th>
              <th className="px-3 py-2 font-medium">Domain</th>
            </tr>
          </thead>
          <tbody>
            {report.listings.map((listing) => {
              const isTarget = listing.url === report.target_url
              return (
                <tr
                  key={`${listing.rank}-${listing.url}`}
                  className={`border-b border-slate-800/80 ${
                    isTarget ? 'bg-sky-500/10' : ''
                  }`}
                >
                  <td className="px-3 py-3 text-slate-300">{listing.rank}</td>
                  <td className="px-3 py-3">
                    <p className={`font-medium ${isTarget ? 'text-sky-200' : 'text-white'}`}>
                      {listing.title}
                      {isTarget && (
                        <span className="ml-2 rounded bg-sky-500/20 px-2 py-0.5 text-xs text-sky-200">
                          Target
                        </span>
                      )}
                    </p>
                    <p className="mt-1 line-clamp-2 text-slate-400">{listing.snippet}</p>
                  </td>
                  <td className="px-3 py-3 text-slate-400">{listing.domain}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
