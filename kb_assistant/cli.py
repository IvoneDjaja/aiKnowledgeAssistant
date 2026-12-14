"""Interactive CLI: python -m kb_assistant.cli"""
from dotenv import load_dotenv

load_dotenv()
from .answer import ask  # noqa: E402


def main():
    print("Knowledge assistant (AI-suggested: verify against the cited source). Ctrl-C to quit.\n")
    while True:
        try:
            q = input("Question> ").strip()
        except (KeyboardInterrupt, EOFError):
            break
        if not q:
            continue
        r = ask(q)
        print(f"\n[{r.status}] {r.text}\n")
        for c in r.citations:
            print(f"  [Source {c['n']}] {c['title']} v{c['version']}, p.{c['page']}" + (f" {c['url']}" if c.get("url") else ""))
        print()


if __name__ == "__main__":
    main()
