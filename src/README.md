# Source code

The code sits in top-level folders, so the run commands in the main README (`uvicorn backend.main:app`, `streamlit run frontend/app.py`) work unchanged:

- [`../backend/`](../backend/): FastAPI service. Search, the Param 2 Embedding client (`services/embedding_service.py`, the only model call), chunking, database models, bookmarks, reminders and history.
- [`../frontend/`](../frontend/): Streamlit interface in English, Hindi and Marathi.
- [`../scripts/`](../scripts/): data import, embedding generation and dataset validation.
- [`../tests/`](../tests/): 127 pytest tests.
- [`../deploy/huggingface/`](../deploy/huggingface/): Docker deployment for Hugging Face Spaces.
