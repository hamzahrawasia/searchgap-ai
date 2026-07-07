"""
One-shot grid scan spike — run the full Local Mode LangGraph audit pipeline.

Usage (from repo root):
  ..\\.venv\\Scripts\\python backend/scripts/spike_grid.py

Configuration:
  - Uses repo root .env
  - Respects MAPS_SEARCH_PROVIDER=mock|serper
  - Uses SERPER_API_KEY when MAPS_SEARCH_PROVIDER=serper

Optional env vars:
  SPIKE_KEYWORD (default: plumber)
  SPIKE_LAT (default: 40.7580)
  SPIKE_LNG (default: -73.9855)
  SPIKE_ZOOM (default: 14)
  SPIKE_SPACING_KM (default: 1.0)
  SPIKE_SIZE (default: 3)
  SPIKE_TARGET_PLACE_ID
  SPIKE_TARGET_TITLE
  PLACES_PROVIDER=mock|google (uses GOOGLE_MAPS_API_KEY when google)
  GAP_SYNTHESIS_PROVIDER=mock|gemini (uses GEMINI_API_KEY when gemini)
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

# Repo root .env (searchgap-ai/.env)
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT / "backend") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "backend"))


async def main() -> None:
    from dotenv import load_dotenv

    from app.graph.local import run_local_audit

    load_dotenv(_REPO_ROOT / ".env")

    keyword = os.environ.get("SPIKE_KEYWORD", "plumber")
    center_lat = float(os.environ.get("SPIKE_LAT", "40.7580"))
    center_lng = float(os.environ.get("SPIKE_LNG", "-73.9855"))
    zoom = int(os.environ.get("SPIKE_ZOOM", "14"))
    spacing_km = float(os.environ.get("SPIKE_SPACING_KM", "1.0"))
    size = int(os.environ.get("SPIKE_SIZE", "3"))
    target_place_id = os.environ.get("SPIKE_TARGET_PLACE_ID") or None
    target_title = os.environ.get("SPIKE_TARGET_TITLE") or None

    if not target_place_id:
        print("Set SPIKE_TARGET_PLACE_ID to run the full LangGraph local audit.")
        return

    result = await run_local_audit(
        keyword=keyword,
        center_lat=center_lat,
        center_lng=center_lng,
        target_place_id=target_place_id,
        target_title=target_title,
        zoom=zoom,
        spacing_km=spacing_km,
        grid_size=size,
    )

    report = result.grid_report
    print(
        f"Grid scan: keyword={keyword!r} center=({center_lat},{center_lng}) "
        f"size={size} spacing_km={spacing_km} zoom={zoom}\n"
    )

    for entry in report.cells:
        rank = entry.target_rank if entry.target_rank is not None else "NR"
        print(f"  {entry.cell.label:>2}  ({entry.cell.lat:.6f},{entry.cell.lng:.6f})  rank={rank}")

    target = result.analysis.target
    print(
        f"\nSummary: ARP={target.average_rank:.1f}  "
        f"local_pack={target.local_pack_pct * 100:.0f}%  "
        f"ranked={target.ranked_cells}/{target.total_cells}  "
        f"best={target.best_label}  worst={target.worst_label}\n"
    )
    print("Top competitors:")
    for comp in result.analysis.top_competitors:
        print(
            f"  {comp.title}  appearances={comp.appearances}  "
            f"avg_rank={comp.avg_rank:.1f}  place_id={comp.place_id}"
        )

    print("\nEnriched competitor profiles:")
    for item in result.enrichment.enriched:
        profile = item.profile
        velocity = (
            f"{profile.review_velocity_per_month:.1f}/mo"
            if profile.review_velocity_per_month is not None
            else "n/a"
        )
        reviews = profile.review_count if profile.review_count is not None else "?"
        rating = profile.rating if profile.rating is not None else "?"
        print(
            f"  {profile.name}  rating={rating}  reviews={reviews}  "
            f"velocity={velocity}  category={profile.primary_category}"
        )
    if result.enrichment.skipped:
        print(f"\nSkipped (no place_id): {', '.join(result.enrichment.skipped)}")

    print(f"\nGap synthesis summary:\n  {result.synthesis.summary}\n")
    print("Action plan:")
    for item in result.final_action_plan:
        print(f"  [{item.priority.upper()}] {item.title}")
        print(f"    {item.description}")
        print(f"    Why: {item.rationale}\n")


if __name__ == "__main__":
    asyncio.run(main())
