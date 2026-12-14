"""Regression check on the golden set: python -m eval.run_eval

Case fields: q, expect (status or list of statuses), doc (a citation title must contain it),
must_contain (strings the answer must include, case-insensitive),
forbid_doc (no citation title may contain it).
"""
import json
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
from kb_assistant import audit  # noqa: E402
from kb_assistant.answer import ask  # noqa: E402

cases = json.loads((Path(__file__).parent / "golden.json").read_text())
passed = 0
for c in cases:
    r = ask(c["q"], user_id="eval")
    expect = c["expect"] if isinstance(c["expect"], list) else [c["expect"]]
    problems = []
    if r.status not in expect:
        problems.append(f"status {r.status} not in {expect}")
    if c.get("doc") and not any(c["doc"].lower() in x["title"].lower() for x in r.citations):
        problems.append(f"no citation from {c['doc']}")
    for s in c.get("must_contain", []):
        if s.lower() not in r.text.lower():
            problems.append(f"missing '{s}'")
    if c.get("forbid_doc") and any(c["forbid_doc"].lower() in x["title"].lower() for x in r.citations):
        problems.append(f"cites forbidden {c['forbid_doc']}")
    ok = not problems
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  got={r.status:<9} score={r.top_score:.2f}  {c['q']}")
    for p in problems:
        print(f"        - {p}")
print(f"\n{passed}/{len(cases)} passed; audit chain intact: {audit.verify()}")
