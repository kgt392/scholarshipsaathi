#!/usr/bin/env bash
# Container start-up (Render or Hugging Face Spaces): build the database, embed passages with Param 2
# (needs the PARAM2_API_URL / PARAM2_API_KEY secrets), then run backend + frontend.
set -u
python -m scripts.import_scholarships
python -m scripts.generate_embeddings || echo "Embedding step failed: search will report it is unavailable; browsing still works."
uvicorn backend.main:app --host 127.0.0.1 --port 8000 &
sleep 4
exec streamlit run frontend/app.py --server.port "${PORT:-7860}" --server.address 0.0.0.0 \
  --server.headless true --server.enableCORS false --server.enableXsrfProtection false \
  --browser.gatherUsageStats false
