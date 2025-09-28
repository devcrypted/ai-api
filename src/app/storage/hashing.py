import hashlib


def _normalize(text: str) -> bytes:
    norm = " ".join(text.strip().split())
    return norm.encode("utf-8")


def chunk_checksum(text: str) -> str:
    return hashlib.blake2b(_normalize(text), digest_size=32).hexdigest()


def document_checksum(texts: list[str]) -> str:
    h = hashlib.blake2b(digest_size=32)
    for t in texts:
        h.update(_normalize(t))
    return h.hexdigest()
