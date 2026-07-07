/** TypeScript types mirroring the FastAPI LocalAuditResponse payload. */

export type AuditMode = 'local_physical' | 'digital_online'

export type ActionPriority = 'high' | 'medium' | 'low'

export interface LocalAuditRequest {
  keyword: string
  center_lat: number
  center_lng: number
  target_place_id: string
  target_title?: string | null
  zoom?: number
  spacing_km?: number
  grid_size?: number
  max_concurrency?: number
  top_n_competitors?: number
}

export interface GridHeatmapPoint {
  label: string
  lat: number
  lng: number
  rank: number | null
}

export interface TargetVisibilitySummary {
  heatmap: GridHeatmapPoint[]
  local_pack_pct: number
  average_rank: number
  ranked_cells: number
  total_cells: number
  best_label: string | null
  worst_label: string | null
}

export interface CompetitorFrequency {
  place_id: string | null
  title: string
  appearances: number
  avg_rank: number
}

export interface PlaceProfile {
  place_id: string
  name: string
  rating: number | null
  review_count: number | null
  primary_category: string | null
  website: string | null
  phone: string | null
  review_velocity_per_month: number | null
}

export interface EnrichedCompetitor {
  grid: {
    title: string
    place_id: string | null
    appearances: number
    avg_rank: number
  }
  profile: PlaceProfile
}

export interface ActionItem {
  priority: ActionPriority
  category: string
  title: string
  description: string
  rationale: string
}

export interface LocalGapSynthesisResult {
  keyword: string
  target_name: string
  summary: string
  gaps_identified: string[]
  action_plan: ActionItem[]
}

export interface GridAnalysis {
  keyword: string
  target: TargetVisibilitySummary
  top_competitors: CompetitorFrequency[]
}

export interface LocalAuditResponse {
  grid_report: {
    keyword: string
    center_lat: number
    center_lng: number
    size: number
    spacing_km: number
  }
  analysis: GridAnalysis
  enrichment: {
    keyword: string
    enriched: EnrichedCompetitor[]
    skipped: string[]
  }
  target_profile: PlaceProfile
  synthesis: LocalGapSynthesisResult
  final_action_plan: ActionItem[]
}

export interface ApiErrorBody {
  detail: string
  service?: string
}

export interface DigitalAuditRequest {
  keyword: string
  target_url: string
  max_serp_results?: number
  max_crawl_urls?: number
  max_concurrency?: number
}

export interface SerpListing {
  rank: number
  title: string
  url: string
  snippet: string
  domain: string
}

export interface SerpSearchReport {
  keyword: string
  target_url: string
  listings: SerpListing[]
  target_serp_position: number | null
}

export interface CrawledPage {
  url: string
  title: string
  headings: string[]
  paragraphs: string[]
  word_count: number
  error: string | null
}

export interface PageCrawlReport {
  target: CrawledPage
  competitors: CrawledPage[]
  skipped: string[]
}

export interface DigitalGapSynthesisResult {
  keyword: string
  target_url: string
  target_name: string
  summary: string
  serp_position: number | null
  gaps_identified: string[]
  action_plan: ActionItem[]
}

export interface DigitalAuditResponse {
  serp_report: SerpSearchReport
  crawl_report: PageCrawlReport
  synthesis: DigitalGapSynthesisResult
  final_action_plan: ActionItem[]
}
