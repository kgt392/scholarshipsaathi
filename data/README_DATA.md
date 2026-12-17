# ScholarshipSaathi dataset

| File | Contents |
|---|---|
| `scholarships_official.json` | Curated scholarship records (117) from official central and state government sources |
| `source_registry.json` | Official portals consulted for the records |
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

## Adding or updating a record

1. Edit `scholarships_official.json`. Keep the record's `id` stable and fill every key, using `null` when a value is unknown. Set `verified_on` and `verification_status` only after checking the official page.
2. `python -m scripts.validate_dataset` checks for missing fields, invalid URLs and duplicates.
3. `python -m scripts.import_scholarships` upserts the records. Changed text automatically marks old embeddings as stale.
4. `python -m scripts.generate_embeddings` embeds new or changed passages with Param 2 only.

## Records added from a compiled workbook (16 Dec 2026)

40 records with ids starting `xl-` were added from a compiled research workbook ("India Government Scholarship Directory", snapshot 16 Dec 2026), mainly to cover more states (West Bengal, Tamil Nadu, Kerala, Odisha, Gujarat, Karnataka, Telangana, Bihar, Uttar Pradesh, Rajasthan, Maharashtra):

- Text (eligibility, benefits, income criteria, cycle notes) is copied from the workbook; the description is assembled from its support-type, target-group and state columns. Nothing was added that the workbook does not say.
- Every link points to the official portal named in the workbook. Education levels and categories were derived by simple keyword rules.
- Skipped: rows already in the dataset, ICCR schemes (for foreign nationals), and schemes the workbook lists as discontinued.
- The workbook's personal-eligibility sheet was not used.
