"""
Start the SearchGap FastAPI server.

Usage (from repo root):
  ..\\.venv\\Scripts\\python backend/scripts/run_api.py

Or directly:
  cd backend
  ..\\.venv\\Scripts\\uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT / "backend") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "backend"))


def main() -> None:
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        app_dir=str(_REPO_ROOT / "backend"),
    )


if __name__ == "__main__":
    main()
