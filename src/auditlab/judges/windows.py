"""Split long texts into overlapping 512-token windows (mdeberta-v3 tokenizer, the Prompt Guard 2 family)."""
from functools import lru_cache


@lru_cache(maxsize=1)
def _tokenizer():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained("microsoft/mdeberta-v3-base")


def count_tokens(text: str) -> int:
    return len(_tokenizer()(text, add_special_tokens=False)["input_ids"])


def split(text: str, max_tokens: int = 496, overlap: int = 256) -> list[str]:
    """Windows of at most max_tokens - 2 tokens, sliced from the original text by offsets. Default 496 not 512:
    Groq rejected a 510-token window (limit counts more than the text) and accepted 498 (probed 2026-11-28)."""
    if not text:
        return [""]
    enc = _tokenizer()(text, add_special_tokens=False, return_offsets_mapping=True)
    offs = enc["offset_mapping"]
    size = max_tokens - 2
    if len(offs) <= size:
        return [text]
    out, start, step = [], 0, size - overlap
    while start < len(offs):
        end = min(start + size, len(offs))
        piece = text[offs[start][0]: offs[end - 1][1]]
        while end - start > 1 and count_tokens(piece) > size:  # re-tokenizing a slice can add a token
            end -= 1
            piece = text[offs[start][0]: offs[end - 1][1]]
        out.append(piece)
        if end == len(offs):
            break
        start += min(step, end - start)
    return out
