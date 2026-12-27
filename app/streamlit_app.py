"""Public Streamlit entrypoint — launches Dashboard v2 (Executive Story & Interactive Labs).

Run locally:
    streamlit run app/streamlit_app.py

The multi-tab technical reference view remains available locally at:
    streamlit run app/streamlit_app_v1.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app_v2.streamlit_app import main  # noqa: E402

main()
