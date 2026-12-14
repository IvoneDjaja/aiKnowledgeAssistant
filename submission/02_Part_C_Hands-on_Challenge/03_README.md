# Part C: Hands-on Challenge

An AI knowledge assistant for customer-service agents, built with Claude (`claude-sonnet-4-6` via LangChain), local embeddings (`all-MiniLM-L6-v2`) and a JSON vector index.

**Result:** 20/20 golden-set cases pass and the audit chain verifies. Ten extra manual questions found two problems (escalation gap, coverage wording needing SME sign-off). See `HANDS_ON_CHALLENGE.md`, sections 10 and 11.

## The 10 steps

| #   | Step                         | Evidence                                                                                                                        |
| --- | ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Upload sample documents      | `sample_data/` (2 of the 50 brochures; the full set and the claims web page are listed in section 3 of `HANDS_ON_CHALLENGE.md`) |
| 2   | Create a prompt              | `code/kb_assistant/answer.py`                                                                                                   |
| 3   | Set up knowledge retrieval   | `code/kb_assistant/ingest.py`, `retrieve.py`                                                                                    |
| 4   | Ask test questions           | `eval/golden.json`, `eval/eval_run_output.txt`, manual questions in section 10.2                                                |
| 5   | Document results             | `HANDS_ON_CHALLENGE.md` (sections 10 and 11)                                                                                    |
| 6   | Understand user requirements | `HANDS_ON_CHALLENGE.md` (sections 1 and 2)                                                                                      |
| 7   | Identify knowledge sources   | `HANDS_ON_CHALLENGE.md` (section 3)                                                                                             |
| 8   | Review security requirements | `HANDS_ON_CHALLENGE.md` (section 4)                                                                                             |
| 9   | Design solution architecture | `HANDS_ON_CHALLENGE.md` (section 5) and Part B                                                                                  |
| 10  | Define testing approach      | `HANDS_ON_CHALLENGE.md` (section 6)                                                                                             |

## Contents

- `01_Final-Output-Evidence/HANDS_ON_CHALLENGE.md`: main write-up.
- `code/`: the assistant (`kb_assistant/`), `requirements.txt`, and the project README with setup steps.
- `eval/`: golden set, runner, and the saved output of the final run (2026-12-14).
- `output/`: with and without RAG comparison runs, and the last 5 entries of the hash-chained audit log (redacted questions only).
- `02_AI-Interaction-Records/`: exported Claude Code sessions (LangChain quickstart, splitter choice, this build). The Part B export also contains part of the build.

## How AI was used

- **Starter agent:** I asked Claude Code to build the LangChain quickstart agent, then pasted terminal errors (a missing `dotenv` module, a validation error, and gateway API key setup) for it to diagnose.
- **Technical choices:** I asked which LangChain splitter suits PDFs and whether Claude can use OpenAI or Voyage AI embeddings. I asked where the Voyage recommendation came from and whether it is free, then chose local HuggingFace embeddings (`all-MiniLM-L6-v2`).
- **RAG comparison:** I asked for the difference between running with and without retrieval, and told Claude to make the change. The two runs are in `output/`.
- **Assistant build:** Claude Code wrote the guardrails, audit log and golden-set evaluation in `kb_assistant/` and `eval/` (the Part B export covers this session).
- **Test, results and write-up:** In this session Claude mapped the 10 steps to the repo, ran the golden set (20/20) and 10 extra manual questions, and drafted `HANDS_ON_CHALLENGE.md` and these READMEs. I asked for the results to be written up and packaged.
- **Verification:** Claude corrected its own earlier counts (50 PDFs, 8 claims questions) after checking the repo. The two weak answers found in the manual questions are reported as findings and not fixed.

## Run it

See `code/README.md`. In short: create a venv, install `requirements.txt`, set `ANTHROPIC_API_KEY` in `.env`, add PDFs under `data/`, then run `python -m kb_assistant.ingest` and `python -m eval.run_eval`. The full repo is needed for the paths to resolve.

## Not included

- API keys and `.env` files.
- The full 50-brochure set and the restricted agency manual.
- The built index (`index/store.json`).

## Known limitations

Keyword-based escalation, score threshold that cannot separate answerable from unanswerable questions, no role-based access, placeholder document metadata, and unconfirmed provider data terms. Details in section 11 of the write-up.
