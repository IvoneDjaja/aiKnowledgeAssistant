# 1. Part B Solution Design Assessment

AI Knowledge Assistant for Customer Service Agents

The repo already has the starting pieces. It holds about 45 insurance product brochures (PDFs) under data/, a LangChain setup, and HuggingFace embeddings. The design below builds on those. I haven't changed any files.

1. Business problem and how AI helps

Problem

- Agents search SOPs and product documents by hand while the customer waits on the line.
- Documents are long PDFs, and several products appear in more than one category folder. Examples are PRUVital Cover and PRUActive Life V. Agents can't easily tell which copy or version is current.
- The costs are long handle time, inconsistent answers between agents, compliance risk (quoting the wrong benefit or exclusion), slow onboarding, and customers who repeat themselves.

How AI helps

- The agent asks a question in plain language, for example "Does PRUShield cover pre-existing conditions?"
- The assistant retrieves the relevant passages and returns a short answer with citations (document, page, section). The agent verifies the answer in one click.
- It is a copilot, not an autopilot. The agent stays the speaker and the decision-maker.

Success metrics

- Average handle time and time-to-answer.
- First-contact resolution.
- Answer accuracy, scored on a golden set of 100–200 questions.
- Citation-click rate and agent satisfaction.
- Escalation rate.

2. Architecture

Agent (CS rep UI / CRM side panel)
│ question (+ product context, no PII)
▼
Orchestrator (LangChain agent, create_agent)
│ 1. guardrails: PII redaction, scope check
│ 2. query rewrite (+ metadata filters: product line, country)
▼
Retriever ──► Vector store (embeddings + metadata)
│ ▲
│ └── Ingestion pipeline: PDF → parse → chunk → embed → index
▼
Top-k chunks (hybrid search + reranker)
▼
LLM (Claude): answer ONLY from the chunks, cite sources, say "not found" otherwise
▼
Answer + citations + confidence → Agent UI → feedback (👍/👎, flag)

Component: User
Choice: CS agent, in a CRM side panel or chat widget
Notes: Role-based access: agents see only the document sets they're entitled to.
────────────────────────────────────────
Component: Knowledge base
Choice: Brochures, SOPs, FAQs, and policy wording, with metadata: product_line,
category, version, effective_date, source_file
Notes: The folder structure in data/ becomes metadata. Duplicate files are
de-duplicated by hash.
────────────────────────────────────────
Component: Ingestion
Choice: PDF loader, then structure-aware chunking (about 500–800 tokens, with
overlap) using langchain-text-splitters. Tables get special handling because
benefit tables are common in the brochures.
Notes: Scheduled re-index when documents change, with versioning.
────────────────────────────────────────
Component: Embeddings and store
Choice: sentence-transformers via langchain-huggingface for the prototype. The
vector store could be Chroma or FAISS locally, then pgvector or a managed store in
production.
Notes: Hybrid search (BM25 plus vectors) helps with product names and codes.
────────────────────────────────────────
Component: RAG
Choice: Retrieve top 20, rerank to 5, then generate with a grounded prompt
Notes: A "no answer, escalate to SME" fallback prevents guessing.
────────────────────────────────────────
Component: LLM
Choice: Claude, for example claude-sonnet-5-5 for answers. A smaller model handles
query rewriting and classification.
Notes: Temperature near 0. The model should be able to say it doesn't know.

Phases

1. Prototype (about 2 weeks): build the ingestion pipeline, vector index and a CLI in this repo, plus a golden question set.
2. Pilot (about 4–6 weeks): a UI for 10–20 agents, with logging and feedback.
3. Production: CRM integration, SSO, monitoring, and a process for keeping documents current.

4. Governance

Data privacy

- Customer data stays out of the model. A PII redaction step (NRIC, policy numbers, names, phone numbers) runs before any prompt is built. The knowledge base holds product and SOP content only, not customer records.
- Use an enterprise LLM agreement with zero data retention and no training on inputs. Deploy in an approved region, since Singapore PDPA and MAS guidelines apply.
- Encrypt data in transit and at rest. Apply least-privilege access, SSO and role-based access to document sets. Keep secrets in a vault, not .env files.

Human review

- The agent always makes the final call. The UI labels answers "AI-suggested, verify with the source".
- Citations are mandatory. An answer without a supporting chunk is suppressed.
- Escalation rules: low retrieval confidence, or topics involving claims decisions, underwriting, financial advice, or complaints, are routed to a human SME instead of getting an AI answer.
- An SME team reviews flagged and sampled answers weekly. Their corrections feed the golden set and the prompts.
- Content owners approve documents before they enter the index.

Auditability

- Log each interaction: timestamp, agent ID, redacted question, retrieved chunk IDs with document versions, model and prompt version, answer, confidence, and feedback.
- Logs are immutable, retained per the compliance policy, and searchable ("what did the assistant say about X on date Y, and from which document version?").
- Version prompts, models and indexes. A regression run on the golden set gates every change.
- Monitor accuracy, hallucination rate, and groundedness (is each claim supported by a cited chunk?). Review quarterly, and run a red-team test for prompt injection (document content cannot override the instructions).

Open questions

1. Should the first scope be only the existing product brochures, or also internal SOPs? SOPs aren't in the repo yet.
2. Are there data-residency or approved-vendor constraints that rule out a hosted LLM API?
3. Where will agents use it: the CRM, a standalone web app, or Slack/Teams?

Once you've answered those, I can start on phase 1: a rebuild of the ingestion and retrieval pipeline from requirements.txt, with cited answers through agent.py. I can also turn this plan into a shareable one-page document if you want one for stakeholders.
