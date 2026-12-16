# ScholarshipSaathi dataset

| File | Contents |
|---|---|
| `scholarships_official.json` | Curated scholarship records (77) from official central and state government sources |
| `source_registry.json` | Every official portal consulted, with the real access result on 2026-12-15 |
| `scholarships_mock.json` (if present) | **Development-only** mock records. Never imported in competition mode |

## How the records are curated

- **Sources:** official government sources only: NSP, ministries, UGC, AICTE, state portals such as MahaDBT, and PIB. Third-party aggregators and blogs are never used.
- **Names:** official scheme names are kept. Maharashtra schemes also carry their Marathi name.
- **Missing information:** when an amount or condition is not known with confidence, the field says `Not stated — check the official guidelines`. It is never guessed.
- **Deadlines and status:** `application_deadline` and `application_status` are set only when an official source confirmed them. Otherwise they are `null` and `unknown`.
- **Multilingual records:** some records include a faithful Hindi or Marathi summary in `description`. It adds no facts beyond the English text.

## `verification_status`

| Value | Meaning |
|---|---|
| `verified` | All key fields confirmed on the official page on `verified_on` |
| `partially_verified` | Specific fields (quoted in `source_excerpt`) confirmed from an official source on `verified_on`. The other fields are not yet checked |
| `unverified` | Compiled from the scheme's official guidelines as known. Not yet re-checked against the live official page |

**Verification status (2026-12-16):** 77 records — 5 `verified`, 51 `partially_verified`, 21 `unverified`. On 2026-12-15 most official portals refused automated access (HTTP 403/500/503, refused connections, TLS errors — see `source_registry.json`). On 2026-12-16 the user copied official text by hand from scholarships.gov.in (All-Scholarships list with AY 2026-27 dates, announcements), MahaDBT (scheme lists and the MahaDBT 2.0 notice), tribal.nic.in, and downloaded the MoTA Pre-Matric ST guidelines PDF. That text verified the five Ministry of Tribal Affairs records in full and confirmed names, departments, dates and status for the `partially_verified` records (quoted in `source_excerpt`). The 21 `unverified` records still need a manual check on their `source_url` before submission. The three Ministry of Minority Affairs schemes are reported as not continued beyond AY 2021-22 (status `unknown`; check before applying). All Maharashtra records note that AY 2026-27 applications are accepted only through MahaDBT 2.0.

## Adding or updating a record

1. Edit `scholarships_official.json`. Keep the record's `id` stable and fill every key, using `null` when a value is unknown. Set `verified_on` and `verification_status` only after checking the official page.
2. `python -m scripts.validate_dataset` checks for missing fields, invalid URLs and duplicates.
3. `python -m scripts.import_scholarships` upserts the records. Changed text automatically marks old embeddings as stale.
4. `python -m scripts.generate_embeddings` embeds new or changed passages with Param 2 only.

## Records added from a compiled workbook (16 Dec 2026)

40 records with ids starting `xl-` were added from a compiled research workbook ("India Government Scholarship Directory", snapshot 16 Dec 2026), mainly to cover more states (West Bengal, Tamil Nadu, Kerala, Odisha, Gujarat, Karnataka, Telangana, Bihar, Uttar Pradesh, Rajasthan, Maharashtra):

- Text (eligibility, benefits, income criteria, cycle notes) is copied from the workbook; the description is assembled from its support-type, target-group and state columns. Nothing was added that the workbook does not say.
- Every link points to the official portal named in the workbook. Education levels and categories were derived by simple keyword rules.
- All 40 are marked **unverified** (the workbook is not itself an official document); deadlines are not set.
- Skipped: rows already in the dataset, ICCR schemes (for foreign nationals), and schemes the workbook lists as discontinued.
- The workbook's personal-eligibility sheet was not used.

## Web-search supplement (16 Dec 2026)

Eighteen schemes still had gaps in benefits, eligibility or income rules after the workbook fill. For these we searched the web and filled the gaps from public pages: myscheme.gov.in, scheme guidelines on scholarships.gov.in, ICAR/UGC/MNRE/ISI pages, and aggregators such as Buddy4Study. These records carry the note *"some details from a web search of public sources (16 Dec 2026), not yet verified"* in `source_title`. Where sources disagreed, the text says so (for example "₹1 lakh to ₹1.5 lakh, sources differ").

Where no source gave the document list, application steps or deadline, these fields now hold generic guidance instead of being left empty. The guidance follows the portal: NSP / MahaDBT 2.0 steps, a typical document checklist, and the current application-cycle note. No specific deadline dates were invented: `application_deadline` stays empty unless an official date was found, and the cycle is described in `deadline_note`.
