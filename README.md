# AI Knowledge Assistant

A retrieval-augmented generation (RAG) prototype that helps customer-service agents find answers in product brochures and service pages during calls. It answers only from approved documents, cites its sources, and says so when it cannot find a reliable answer.

The business case, architecture and governance design are in [`doc/SOLUTION_DESIGN_ASSESSMENT.md`](doc/SOLUTION_DESIGN_ASSESSMENT.md) and the one-page brief [`doc/knowledge-assistant-brief.html`](doc/knowledge-assistant-brief.html).

## How it works

```
question -> redact personal data -> high-risk check -> retrieve -> grounded answer -> citation check -> audit log
```

1. **Redact.** NRIC, phone, email and policy numbers are replaced with tags before anything reaches the model.
2. **High-risk check.** Claims decisions, underwriting, plan recommendations and complaints are escalated to a human and never answered (`HIGH_RISK_TERMS` in `kb_assistant/config.py`).
3. **Retrieve.** Vector search over the index, filtered to approved documents and optional access categories, then a keyword boost to help with product names.
4. **Answer.** The LLM may use only the numbered sources and must cite each claim. If the sources do not answer, it replies `NO_ANSWER`.
5. **Citation check.** An answer with no valid citation is replaced by "I couldn't find a reliable answer".
6. **Audit.** Every interaction is appended to `logs/audit.jsonl` as a hash-chained record, so edits or deletions can be detected.

## Setup

Requires Python 3.13 and an Anthropic API key.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.dev .env        # then set ANTHROPIC_API_KEY (and ANTHROPIC_BASE_URL if you use a gateway)
```

The embedding model (`all-MiniLM-L6-v2`) runs locally and downloads on first use. Nothing from `.env` is committed.

## Usage

Put PDFs under `data/` (any subfolder; the folder path becomes the document category). Public web pages are listed in `WEB_SOURCES` in `kb_assistant/config.py` (currently the claims page). Then:

```bash
.venv/bin/python -m kb_assistant.ingest   # build the index (re-run after adding or changing documents)
.venv/bin/python -m kb_assistant.cli      # ask questions interactively
.venv/bin/python -m eval.run_eval         # run the golden-set regression check
```

The index is saved to `index/store.json`, so new files are not searchable until you run ingest again. Web pages are snapshots too: re-run ingest to refresh them. Each page's version is a hash of its text, and citations show its URL. Identical PDFs in several folders are indexed once, with all their categories kept.

## Layout

| Path | Purpose |
|---|---|
| `kb_assistant/ingest.py` | PDF loading, de-duplication, chunking, embedding |
| `kb_assistant/retrieve.py` | Filtered hybrid retrieval |
| `kb_assistant/answer.py` | Main flow, prompt, abstention and citation rules |
| `kb_assistant/guardrails.py` | PII redaction and high-risk topic detection |
| `kb_assistant/audit.py` | Tamper-evident log and `verify()` |
| `kb_assistant/config.py` | Models, chunk sizes, thresholds, prompt version |
| `eval/golden.json` | Questions with expected status, source document and key facts |
| `eval/run_eval.py` | Runs the golden set |
| `data/` | PDF source documents (product brochures) |
| `data_restricted/` | Documents deliberately kept out of the index (agency C&C manual) |

## Evaluation

`eval/golden.json` holds 20 cases. Each can specify the expected status (`answered`, `no_answer`, `escalated`), a document that must be cited (`doc`), terms the answer must contain (`must_contain`), and a document that must not be cited (`forbid_doc`). Run it after any change to prompts, thresholds, chunking or documents.

## Known limitations

- **Small golden set.** 20 cases is a smoke test. Accuracy claims need a larger set written with subject-matter experts.
- **Weak score threshold.** Retrieval scores for answerable and unanswerable questions overlap (about 0.52 to 0.75 versus 0.19 to 0.52), so `MIN_SCORE` cannot separate them. Refusals rely on the model's own abstention. A reranker or an answer-support check would be a better guard.
- **Keyword-based escalation.** `HIGH_RISK_TERMS` only catches listed phrasings. A reworded advice request can get through.
- **Placeholder metadata.** Every document is marked `approved` and its version is a content hash. There is no real owner, effective date or approval workflow yet.
- **Access control is not wired up.** Category filtering exists in `retrieve()`, but nothing maps a login to `allowed_categories`.
- **Agency manual excluded.** `data_restricted/agency-cnc-manual.pdf` is written for agency consultants, so it is not indexed. Wire up category filtering by role before adding it back.
- **Web snapshots.** The claims page has no version or date, so answers go stale until ingest is re-run, and there is no schedule for that yet.
- **Not done yet:** conflict detection between documents, a UI, and CRM integration.

## Privacy note

Questions are redacted before they are sent to the LLM provider, but the document text is sent as context. Check your provider's terms for data retention and location before using real content.
