import type { GridHeatmapPoint } from '../types/audit'

const GRID_ROWS: string[][] = [
  ['NW', 'N', 'NE'],
  ['W', 'C', 'E'],
  ['SW', 'S', 'SE'],
]

function rankColor(rank: number | null): string {
  if (rank === null) return 'bg-slate-700 text-slate-300 border-slate-600'
  if (rank === 1) return 'bg-emerald-500/90 text-slate-950 border-emerald-400'
  if (rank <= 3) return 'bg-amber-400/90 text-slate-950 border-amber-300'
  if (rank <= 10) return 'bg-orange-500/80 text-white border-orange-400'
  return 'bg-rose-600/80 text-white border-rose-500'
}

function rankLabel(rank: number | null): string {
  return rank === null ? 'NR' : `#${rank}`
}

interface GridHeatmapProps {
  points: GridHeatmapPoint[]
}

export function GridHeatmap({ points }: GridHeatmapProps) {
  const byLabel = new Map(points.map((point) => [point.label, point]))

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
      <h3 className="mb-1 text-lg font-semibold text-white">Visibility heatmap</h3>
      <p className="mb-4 text-sm text-slate-400">
        Target rank at each grid point (green = #1, amber = local pack, red = weak)
      </p>
      <div className="mx-auto grid max-w-xs grid-cols-3 gap-2">
        {GRID_ROWS.flat().map((label) => {
          const point = byLabel.get(label)
          const rank = point?.rank ?? null
          return (
            <div
              key={label}
              className={`flex aspect-square flex-col items-center justify-center rounded-xl border text-center ${rankColor(rank)}`}
            >
              <span className="text-xs font-bold opacity-80">{label}</span>
              <span className="text-lg font-bold">{rankLabel(rank)}</span>
            </div>
          )
        })}
      </div>
      <div className="mt-4 flex flex-wrap gap-3 text-xs text-slate-400">
        <span className="flex items-center gap-1">
          <span className="h-3 w-3 rounded bg-emerald-500" /> #1
        </span>
        <span className="flex items-center gap-1">
          <span className="h-3 w-3 rounded bg-amber-400" /> #2–3
        </span>
        <span className="flex items-center gap-1">
          <span className="h-3 w-3 rounded bg-rose-600" /> #11+ / NR
        </span>
      </div>
    </div>
  )
}
