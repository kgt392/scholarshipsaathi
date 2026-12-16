# ScholarshipSaathi — submission sheet

BharatGen Embeddathon 2026 (IIT Bombay / Techfest). Submissions close **6 pm IST, 17 Dec 2026**; API access ends at the same time.

| Form field | Answer |
|---|---|
| Team ID | TM-6B3A39CB165 |
| Competition ID | BGA-DAC5730D2A3E |
| Team | Solo |
| Product name | ScholarshipSaathi |
| GitHub repository | https://github.com/kgt392/scholarshipsaathi |
| README | https://github.com/kgt392/scholarshipsaathi#readme |
| Evaluation | https://github.com/kgt392/scholarshipsaathi/blob/main/evaluation/evaluation_results.md |
| Demo link | _(recorded walkthrough video link; optional)_ |
| AI model used | BharatGen **Param 2 Embedding 1B** (`param2-embedding`), via the event API. No other AI model. |
| API key used | The team's event key from techfest26.bharatgen.com. Copy it from your local `.env` (`PARAM2_API_KEY`) straight into the official form; it is never stored in the repository. |

## One-line description

Finds government scholarships by meaning, in English, Hindi, Marathi and other Indian languages, and links each result to its official source. Param 2 Embedding is the only AI model in the product.

## Short description (≈100 words)

Students miss scholarships because the information is spread over dozens of English-only government portals. ScholarshipSaathi puts 117 central and state schemes in one place. A student describes their situation in their own language, for example "मला पदव्युत्तर शिक्षणासाठी शिष्यवृत्ती हवी आहे". Param 2 Embedding matches the meaning against each scheme's eligibility, benefits and process text, so a Hindi or Marathi question finds English scheme text. Each result shows why it matched, the deadline, and the official link. Off-topic questions return nothing instead of a wrong answer. Bookmarks, comparison of up to three schemes, reminders and search history are included. The product generates no text: it only finds and shows official content.

## Model calls (also in the README)

1. **Indexing:** `scripts/generate_embeddings.py` embeds each scheme passage once (batches of 16), and the vectors are stored in SQLite with `model_id`.
2. **Search:** `POST /api/v1/search` embeds the user's query once, with the instruction "Retrieve text based on user query." (query vectors are cached in memory).

There are no other model calls: no LLM, translation, re-ranker or other embedding model.

## Results (real Param 2 run, 16 Dec 2026)

Recall@5 **0.739** · MRR@10 **0.826** · cross-language success **0.885** · off-topic rejection **1.0** (64 labelled queries in English, Hindi and Marathi).
