# Part B: Solution Design Assessment

**Scenario:** customer-service agents spend hours searching SOPs and product documents during calls. The design is an AI knowledge assistant that answers from approved documents and cites its sources.

**Tool used:** Claude Code (Sonnet 5.5), working inside the repository for Part C so the design builds on the real documents and code.

## Contents

| Folder                       | File                             | What it is                                                                                                                                                        |
| ---------------------------- | -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `01_Final-Output-Evidence/`  | `SOLUTION_DESIGN_ASSESSMENT.md`  | Full design: business problem, how AI helps, architecture, user, LLM, knowledge base, guardrails, metrics, open questions                                         |
|                              | `knowledge-assistant-brief.html` | One-page stakeholder brief (open in a browser)                                                                                                                    |
| `02_AI-Interaction-Records/` | `2026-12-14-source.txt`          | Exported Claude Code session. It starts with the design and the one-page brief, then continues into building the prototype and choosing which documents to index. |

## How AI was used

- **Design plan:** I gave Claude Code a structured prompt (business problem, architecture, governance), and it first read the repository so the plan built on the existing brochures and LangChain setup. It produced the design document.
- **Stakeholder brief:** I asked for a one-page version, and Claude generated the HTML brief from the design.
- **Decisions I made:** I asked whether to index the claims web page, and Claude recommended it after fetching it. I asked whether to remove the agency manual, and Claude recommended keeping it out of the index because of its audience and sensitive contract terms. I accepted both recommendations.
- **Limits:** Claude fetched the claims page through a summarising tool, so it said it had not seen the exact text. The design's metrics and targets are proposals, not measured results.
- **Not covered here:** TODO (author to confirm) what you edited or rewrote by hand, and anything you rejected.

## How to read it

Start with the brief, then the full design document.

## Notes

- The design was written before the prototype. The prototype is in Part C.
- Open questions (SOP availability, data residency, delivery channel) are listed at the end of the design document.
