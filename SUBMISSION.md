# ScholarshipSaathi — submission form answers

Form: bharatgen.com/events/embeddathon/submissions/ · closes **9 pm IST, 17 Dec 2026** · the team lead submits once.

## Your project

**1. Project name**
ScholarshipSaathi

**2. Use case**
Indian students miss scholarships they qualify for because the information is spread over dozens of government portals, written in official English jargon ("post-matric", "freeship", "non-creamy layer"). A student in Nashik types "मला पदव्युत्तर शिक्षणासाठी शिष्यवृत्ती हवी आहे" (I need a scholarship for my postgraduate studies). ScholarshipSaathi returns the Eklavya Scholarship and the National Scholarship for PG Studies, with eligibility, deadline and the official MahaDBT/NSP link, even though those schemes are written in English.

**3. What it does (2–3 lines)**
It searches 117 official central and state scholarship schemes by meaning, not keywords. Param 2 Embedding turns the student's question, in any Indian language, and every scheme passage into vectors, and cosine similarity ranks the schemes. Off-topic questions fall below a 0.55 cut-off and get "no relevant scholarship" instead of a wrong answer.

**4. Who it's for**
School and college students, and their parents, across India, especially first-generation learners who are more comfortable in Hindi, Marathi or another Indian language than in English. Also teachers, NGO workers and college scholarship cells who help students apply.

**5. Future plans / vision**
- Verify every scheme against its official notification and add all states' schemes.
- Profile-based matching that checks income, category and marks.
- Deadline alerts by SMS or WhatsApp.
- A voice search front end.
- An interface in all 22 scheduled languages.
- Run Param 2 locally from the open weights so the service doesn't depend on the event API.

**6. GitHub repository link**
https://github.com/kgt392/scholarshipsaathi (make it **public** before submitting)

**7. Languages tested on**
English, Hindi (including romanised Hinglish), Marathi: 64 labelled queries. Search accepts all 22 scheduled languages + English; the others were not formally evaluated.

**8. Live demo link (optional, preferred)**
_(Hugging Face Space URL once deployed; check that it opens in a private window)_

**9. Presentation link (optional)**
Explainer video: https://youtu.be/gCtuUg9QxAU
App demo video: https://youtu.be/r_s9TyE8ZGQ
(Both are also in the repo's `extra/` folder.)

## Inside the repo

**10. README.md**: present. It covers what the app does and for whom, how to run it, every model call, results, languages tested and credits.
**11. Evaluation**: `evaluation/` holds 64 labelled test queries, real outputs and results, plus a **keyword-search (BM25) comparison**:
- Param 2: Recall@5 0.739 and MRR 0.826.
- Keyword search: Recall@5 0.403 and MRR 0.526.
- Cross-language success: 0.885 for Param 2 vs 0.500 for keyword search.
- Off-topic rejection: 1.0 for Param 2 vs 0.0 for keyword search.

## Your team

| Field | Answer |
|---|---|
| 12. API key used | Copy `PARAM2_API_KEY` from your local `.env` into the form. It is never in the repo. |
| 13. Solo or team, and team name | Solo; team name = _your full name_ |
| 14. Techfest Team ID and Competition ID | TM-6B3A39CB165 · BGA-DAC5730D2A3E |
| 15. Full names of all members | _your full name, as on the certificate_ |
| 16. Team lead's email and phone | _fill in_ |
| 17. Team background | _tech / non-tech / mixed_ |
| 18. In person or online | _fill in_ |
| 19. Age | _fill in_ |

## Confirm

**20. Declaration**: true. Param 2 Embedding is the only AI model in the product, and the README lists every model call (indexing and query embedding). The work is our own.
**21. Judging**: agree.
