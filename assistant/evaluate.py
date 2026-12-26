"""Measure the search and the refusals. Run: python -m assistant.evaluate"""

import csv

from assistant.answer import MIN_SCORE, Assistant

FILES = {
    "Development questions": "data/policy_eval.csv",
    "New questions": "data/new_questions.csv",
}


def load(path: str) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def evaluate(rows: list[dict], min_score: float = MIN_SCORE) -> dict:
    a = Assistant(min_score=min_score)
    known = [r for r in rows if r["expected_section"]]
    unknown = [r for r in rows if not r["expected_section"]]
    found = [[h.section.title for h in a.search.find(r["question"])] for r in known]
    answers = [a.ask(r["question"]) for r in known]
    return {
        "right section first": sum(f[0] == r["expected_section"] for f, r in zip(found, known))
        / len(known),
        "right section in top 3": sum(r["expected_section"] in f for f, r in zip(found, known))
        / len(known),
        "correct answer": sum(
            x.found and r["must_contain"] in x.answer for x, r in zip(answers, known)
        )
        / len(known),
        "correct refusal": sum(not a.ask(r["question"]).found for r in unknown) / len(unknown),
    }


def main():
    for name, path in FILES.items():
        rows = load(path)
        print(f"{name} ({len(rows)})")
        for metric, v in evaluate(rows).items():
            print(f"  {metric:24} {v:.0%}")
        a = Assistant()
        for r in rows:
            x = a.ask(r["question"])
            ok = (
                (x.found and r["must_contain"] in x.answer)
                if r["expected_section"]
                else not x.found
            )
            if not ok:
                print(f"  wrong: {r['question']}  ->  {x.source or 'refused'}")
        print()


if __name__ == "__main__":
    main()
