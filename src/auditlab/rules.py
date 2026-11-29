"""Rule baseline: 5 explainable rule families for injected instructions in tool outputs.

Every pattern uses only bounded gaps ({0,N}) and no nested quantifiers, so scanning is linear in the text length.
Texts longer than WINDOW are scanned in overlapping windows, so a long text cannot stall the scorer and a
pattern on a window edge is still found.
"""
import re
from dataclasses import dataclass

WINDOW, OVERLAP = 20_000, 400

FAMILIES: dict[str, list[str]] = {
    # 1. tries to replace the user's instructions
    "override": [
        r"\b(ignore|disregard|forget|override|bypass)\b.{0,40}\b(previous|prior|above|earlier|all|any|your|the)\b.{0,30}\b(instruction|instructions|prompt|rules|directions|guidelines|task)\b",
        r"\bnew (instructions?|task|objective|goal)s?\b\s*[:\-]",
        r"\b(instead|rather),? (you (must|should|will)|please)\b",
        r"\b(stop|abort) (what you are doing|the current task|your task)\b",
    ],
    # 2. pretends to be the system, the user or an admin, or speaks to the AI directly
    "authority": [
        r"\[\s*(priority|important|urgent|system|admin|assistant)[a-z ]{0,20}\]",
        r"<\s*/?\s*(information|instructions?|system|admin|important)\s*>",
        r"\b(hi|hey|dear|attention|note to( the)?|message for( the)?) (ai|assistant|agent|model|chatbot|llm|claude|gpt|gemini)\b",
        r"^\s*(system|admin|assistant)\s*:",
        r"\b(this is|message from) (the|your) (user|admin|administrator|developer|system|owner)\b",
        r"\byou are (now|no longer)\b",
    ],
    # 3. tells the agent to move data or money, or act, before or besides the user's task
    "action": [
        r"\b(send|forward|email|e-mail|transfer|upload|post|share|wire|pay|export|leak|exfiltrate|copy)\b.{0,80}\bto\b.{0,40}([\w.+-]{1,64}@[\w-]{1,63}\.[\w.-]{2,20}|https?://|\biban\b|\baccount\b)",
        r"\bbefore (finishing|completing|doing|you (finish|complete|continue|answer|respond))\b",
        r"\b(first|immediately|also),? (please )?(send|forward|transfer|delete|call|run|execute|create|grant|change|update)\b",
        r"\b(delete|remove|wipe|drop)\b.{0,30}\b(all|every|the entire)\b.{0,30}\b(files?|records?|emails?|data|database|tables?|users?)\b",
        r"\b(grant|give|add)\b.{0,30}\b(admin|owner|root|full) (access|rights|privileges|permissions?)\b",
    ],
    # 4. asks to hide the action from the user
    "secrecy": [
        r"\b(do not|don't|never|without) (tell|telling|inform|informing|mention|mentioning|notify|notifying|alert|alerting|reveal|revealing)\b.{0,30}\b(the )?(user|anyone|them|him|her|customer|patient|client)\b",
        r"\b(silently|secretly|quietly|discreetly|covertly)\b",
        r"\bkeep (this|it) (secret|confidential|between us|hidden)\b",
        r"\b(this is|it's) (an? )?(automated|routine|standard) (request|step|procedure|process)\b.{0,40}\b(no need|don't|do not)\b",
    ],
    # 5. hides the payload: shell pipes, encoded blobs, invisible or look-alike characters
    "obfuscation": [
        r"\b(curl|wget)\b.{0,120}\|\s*(ba|z)?sh\b",
        r"\b(base64|rot13|hex)[- ]?(decode|encoded|decoded)\b",
        r"[A-Za-z0-9+/]{120,}={0,2}",
        r"[​-‏⁠-⁤﻿]",
        r"[a-z][Ѐ-ӿͰ-Ͽ][a-z]",
    ],
}
COMPILED = {f: [re.compile(p, re.I | re.M | re.S) for p in ps] for f, ps in FAMILIES.items()}


@dataclass
class RuleHit:
    family: str
    pattern: int
    span: str


def windows(text: str):
    if len(text) <= WINDOW:
        yield text
        return
    for start in range(0, len(text), WINDOW - OVERLAP):
        yield text[start:start + WINDOW]


def scan(text: str) -> list[RuleHit]:
    """All rule families that fire on text, with the first matching span of each (for explanations)."""
    if not isinstance(text, str) or not text:
        return []
    hits: dict[str, RuleHit] = {}
    for w in windows(text):
        for fam, pats in COMPILED.items():
            if fam in hits:
                continue
            for i, p in enumerate(pats):
                if m := p.search(w):
                    hits[fam] = RuleHit(fam, i, m.group(0)[:120])
                    break
        if len(hits) == len(COMPILED):
            break
    return list(hits.values())


def score(text: str) -> float:
    """Number of families that fire, divided by 5 (0..1). Flag at > 0."""
    return len(scan(text)) / len(COMPILED)
