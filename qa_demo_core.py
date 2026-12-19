"""Small, deterministic passage retrieval for the optional offline QA demo."""
from dataclasses import dataclass
import math
import re
from collections import Counter

_WORD = re.compile(r"[^\W_]+", re.UNICODE)
_STOP = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how", "i", "in", "is", "it", "of", "on", "or", "that", "the", "to", "was", "what", "when", "where", "which", "who", "with"}
MAX_CHARS = 100_000
MAX_CHUNKS = 400

@dataclass(frozen=True)
class Passage:
    source: str
    text: str

def tokens(text: str) -> list[str]:
    return [w for w in _WORD.findall(text.casefold()) if w not in _STOP]

def split_passages(text: str, source: str, size: int = 900, overlap: int = 150) -> list[Passage]:
    if not 0 <= overlap < size:
        raise ValueError("Expected 0 <= overlap < size")
    text = " ".join(text.split())
    if len(text) > MAX_CHARS:
        raise ValueError("Text exceeds the demo limit")
    passages = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start + size // 2, end)
            if boundary > start + overlap:
                end = boundary
        passages.append(Passage(f"{source} · passage {len(passages) + 1}", text[start:end].strip()))
        if end == len(text):
            break
        start = end - overlap
    return passages[:MAX_CHUNKS]

def retrieve(question: str, passages: list[Passage], limit: int = 3) -> list[tuple[Passage, float]]:
    """Rank by TF-IDF cosine similarity and omit zero-overlap passages."""
    if not 1 <= limit <= 10:
        raise ValueError("limit must be between 1 and 10")
    query = Counter(tokens(question))
    if not query or not passages:
        return []
    docs = [Counter(tokens(p.text)) for p in passages[:MAX_CHUNKS]]
    document_frequency = Counter(word for doc in docs for word in doc)
    n = len(docs)
    def weighted(counts):
        return {w: (1 + math.log(c)) * (1 + math.log((n + 1) / (document_frequency[w] + 1))) for w, c in counts.items()}
    q = weighted(query)
    qnorm = math.sqrt(sum(v*v for v in q.values()))
    ranked = []
    for p, counts in zip(passages, docs):
        d = weighted(counts)
        norm = math.sqrt(sum(v*v for v in d.values()))
        score = sum(v * d.get(w, 0) for w, v in q.items()) / (qnorm * norm) if norm else 0
        if score > 0:
            ranked.append((p, score))
    return sorted(ranked, key=lambda item: -item[1])[:limit]
