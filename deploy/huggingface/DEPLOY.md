# Deploying to Hugging Face Spaces

The Space builds directly from the public GitHub repository.

1. Create a new Space with SDK **Docker**, template **Blank** and hardware **CPU basic**.
2. Add two files to the Space:
   - `Dockerfile`, with the contents of [`Dockerfile`](Dockerfile)
   - `README.md`, with the contents of [`SPACE_README.md`](SPACE_README.md). Its front matter sets `sdk: docker` and `app_port: 7860`.
3. Under **Settings → Variables and secrets**, add two secrets:
   - `PARAM2_API_URL`: the Param 2 embeddings endpoint
   - `PARAM2_API_KEY`: the API key
4. The Space builds in about 5–10 minutes. On start-up, [`start.sh`](start.sh):
   - imports the 117 schemes;
   - embeds them with Param 2 (about 1–2 minutes);
   - starts the FastAPI backend on port 8000;
   - serves the Streamlit app on port 7860.

The API key stays server-side, so visitors never see it. If Param 2 is unreachable, search returns a clear "unavailable" message, and browsing, filters, bookmarks, comparison and reminders keep working.

## Render (free plan)

[`render.yaml`](../../render.yaml) at the repository root defines the service. In Render, choose **New → Blueprint**, select this repository, and enter `PARAM2_API_URL` and `PARAM2_API_KEY` when prompted. Render builds the same Dockerfile and serves the app on its `PORT`.
