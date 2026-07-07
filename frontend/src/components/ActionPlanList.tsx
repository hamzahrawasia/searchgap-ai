import type { ActionItem } from '../types/audit'

const PRIORITY_STYLES: Record<ActionItem['priority'], string> = {
  high: 'border-rose-500/50 bg-rose-500/10 text-rose-300',
  medium: 'border-amber-500/50 bg-amber-500/10 text-amber-200',
  low: 'border-slate-600 bg-slate-800/80 text-slate-300',
}

interface ActionPlanCardProps {
  item: ActionItem
  index: number
}

export function ActionPlanCard({ item, index }: ActionPlanCardProps) {
  return (
    <article className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
      <div className="mb-3 flex items-start justify-between gap-3">
        <span className="text-sm font-medium text-slate-500">#{index + 1}</span>
        <span
          className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold uppercase ${PRIORITY_STYLES[item.priority]}`}
        >
          {item.priority}
        </span>
      </div>
      <h4 className="text-base font-semibold text-white">{item.title}</h4>
      <p className="mt-2 text-sm leading-relaxed text-slate-300">{item.description}</p>
      <p className="mt-3 rounded-lg bg-slate-950/80 px-3 py-2 text-sm text-slate-400">
        <span className="font-medium text-slate-300">Why: </span>
        {item.rationale}
      </p>
      <p className="mt-2 text-xs uppercase tracking-wide text-slate-500">{item.category}</p>
    </article>
  )
}

interface ActionPlanListProps {
  summary: string
  gaps: string[]
  items: ActionItem[]
}

export function ActionPlanList({ summary, gaps, items }: ActionPlanListProps) {
  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
        <h3 className="text-lg font-semibold text-white">Gap analysis</h3>
        <p className="mt-3 text-sm leading-relaxed text-slate-300">{summary}</p>
        {gaps.length > 0 && (
          <ul className="mt-4 list-inside list-disc space-y-1 text-sm text-slate-400">
            {gaps.map((gap) => (
              <li key={gap}>{gap}</li>
            ))}
          </ul>
        )}
      </div>
      <div>
        <h3 className="mb-4 text-lg font-semibold text-white">Action plan</h3>
        <div className="space-y-4">
          {items.map((item, index) => (
            <ActionPlanCard key={`${item.title}-${index}`} item={item} index={index} />
          ))}
        </div>
      </div>
    </div>
  )
}
