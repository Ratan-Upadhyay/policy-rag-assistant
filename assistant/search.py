"""Cut the policies into sections and find the best ones for a question (BM25)."""

import math
import re
from dataclasses import dataclass
from pathlib import Path

STOP_WORDS = """
a an the is are do does i my me for to of in on at can will what when how many much get be
it this that and or if from with by should there you we our
"""
STOP = frozenset(STOP_WORDS.split())

# Words that employees use, and the words of the policies
SAME = {
    "wifi": "internet",
    "chatgpt": "ai tools",
    "mother": "parents",
    "father": "parents",
    "client": "customer",
    "stolen": "lost",
    "money": "allowance",
    "dubai": "outside india another city",
    "spend": "budget",
    "sum insured": "cover insurance",
    "metro": "metro cities",
}


@dataclass(frozen=True)
class Section:
    doc: str
    title: str
    text: str

    @property
    def source(self) -> str:
        return f"{self.doc} > {self.title}"


@dataclass(frozen=True)
class Hit:
    section: Section
    score: float


def load_sections(folder: str = "data/policies") -> list[Section]:
    """One heading is one section. The titles stay with the text, because they carry the topic."""
    out = []
    for path in sorted(Path(folder).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        doc = re.search(r"^# (.+)", text, flags=re.MULTILINE).group(1).strip()
        for part in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
            title, body = part.split("\n", 1)
            out.append(Section(doc, title.strip(), body.strip()))
    return out


def words(text: str) -> list[str]:
    found = re.findall(r"[a-z0-9]+", text.lower())
    return [re.sub(r"(ing|es|s)$", "", w) if len(w) > 4 else w for w in found if w not in STOP]


def expand(question: str) -> str:
    q = question.lower()
    return " ".join([question, *(v for k, v in SAME.items() if k in q)])


class Search:
    def __init__(self, sections: list[Section], k: float = 1.5, b: float = 0.75):
        self.sections, self.k, self.b = sections, k, b
        self.docs = [words(f"{s.doc} {s.title} {s.text}") for s in sections]
        self.avg = sum(map(len, self.docs)) / len(self.docs)
        n = len(self.docs)
        self.idf = {}
        for w in {w for d in self.docs for w in d}:
            c = sum(w in d for d in self.docs)
            self.idf[w] = math.log(1 + (n - c + 0.5) / (c + 0.5))

    def _score(self, query: set[str], doc: list[str]) -> float:
        total = 0.0
        for w in query:
            f = doc.count(w)
            norm = f + self.k * (1 - self.b + self.b * len(doc) / self.avg)
            total += self.idf.get(w, 0.0) * f * (self.k + 1) / norm
        return total

    def find(self, question: str, n: int = 3) -> list[Hit]:
        query = set(words(expand(question)))
        hits = [Hit(s, self._score(query, d)) for s, d in zip(self.sections, self.docs)]
        return sorted(hits, key=lambda h: -h.score)[:n]
