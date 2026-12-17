# Deploying to Hugging Face Spaces

1. Make the GitHub repository public (the Space builds from it).
2. On huggingface.co: **New Space**, name `scholarshipsaathi`, SDK **Docker**, template **Blank**, hardware **CPU basic (free)**, visibility **Public**.
3. In the Space, **Files → Add file → Create a new file**:
   - `Dockerfile`: paste the contents of `deploy/huggingface/Dockerfile`.
   - `README.md`: replace it with the contents of `deploy/huggingface/SPACE_README.md`.
4. **Settings → Variables and secrets → New secret** (secrets stay private):
   - `PARAM2_API_URL`: the event endpoint
   - `PARAM2_API_KEY`: the team key
5. The Space builds (about 5 minutes) and starts. Start-up embeds the 117 schemes with Param 2 (about 1–2 minutes), then the app opens at `https://huggingface.co/spaces/<user>/scholarshipsaathi`.

The API key is used only on the server; visitors never see it. Event API access ends at 7 pm IST on 17 Dec 2026. After that, search returns a clear "unavailable" message, while browsing, filters, bookmarks, comparison and reminders keep working.
