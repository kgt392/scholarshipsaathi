# ScholarshipSaathi on Hugging Face Spaces (Docker SDK).
# Builds from the public GitHub repository. Param 2 credentials come ONLY from the
# Space's private secrets (PARAM2_API_URL, PARAM2_API_KEY); nothing secret is in this file.
FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user PATH=/home/user/.local/bin:$PATH
WORKDIR /home/user/app

RUN git clone --depth 1 https://github.com/kgt392/scholarshipsaathi.git .
RUN pip install --no-cache-dir --user -r requirements.txt

ENV APP_MODE=competition \
    EMBEDDING_PROVIDER=param2 \
    PARAM2_MODEL=param2-embedding \
    SEARCH_MIN_SCORE=0.55 \
    BACKEND_URL=http://127.0.0.1:8000

EXPOSE 7860
CMD ["bash", "deploy/huggingface/start.sh"]
