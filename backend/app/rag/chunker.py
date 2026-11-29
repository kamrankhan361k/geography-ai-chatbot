"""Document chunking (assignment section 24): cleaning + sentence-aware
chunking with overlap. Pure Python, no external dependencies."""

import re

_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")


def clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def split_sentences(text: str) -> list[str]:
    sentences = [s.strip() for s in _SENTENCE_RE.split(text) if s.strip()]
    # keep very long "sentences" intact rather than hard-cutting mid-word
    return sentences or [text]


def chunk_text(text: str, max_chars: int = 900, overlap_sentences: int = 1) -> list[str]:
    """Pack sentences into chunks of at most max_chars, carrying the last
    `overlap_sentences` sentences into the next chunk for continuity."""
    sentences = split_sentences(clean_text(text))
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    for sentence in sentences:
        add = len(sentence) + (1 if current else 0)
        if current and current_len + add > max_chars:
            chunks.append(" ".join(current))
            current = current[-overlap_sentences:] if overlap_sentences else []
            current_len = sum(len(s) + 1 for s in current)
        current.append(sentence)
        current_len += add
    if current:
        chunks.append(" ".join(current))
    return [c for c in chunks if c.strip()]
