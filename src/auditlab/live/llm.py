"""The agent's brain: one OpenAI-compatible client with provider fallback.

Order: Gemini free tier (flash, then flash-lite) -> Groq -> OpenRouter free model. A provider without a key is skipped. A provider that times
out, answers 429/5xx/4xx or returns nothing is skipped too. Every completion says which provider answered and what the
earlier attempts were, so the screen can show a brain switch. Keys are read from the environment and never stored in
errors, attempts or repr.
"""
import asyncio
import os
import time
from dataclasses import dataclass, field
from typing import Mapping

import httpx


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str
    model: str
    key_env: str


PROVIDERS = [
    Provider("gemini", "https://generativelanguage.googleapis.com/v1beta/openai", "gemini-3.8-flash", "GEMINI_API_KEY"),
    # The bigger Gemini Flash models time out or answer 503 "high demand" on the free tier at busy moments (observed
    # 2026-11-29); the lite model answered in 1.3 s with a correct tool call. The screen shows whichever answered.
    Provider("gemini-lite", "https://generativelanguage.googleapis.com/v1beta/openai", "gemini-3.1-flash-lite",
             "GEMINI_API_KEY"),
    Provider("groq", "https://api.groq.com/openai/v1", "openai/gpt-oss-120b", "GROQ_API_KEY"),
    Provider("openrouter", "https://openrouter.ai/api/v1", "nvidia/nemotron-3-ultra-550b-a55b:free",
             "OPENROUTER_API_KEY"),
]


@dataclass
class Attempt:
    provider: str
    outcome: str  # ok | no key | 429 | 5xx | 4xx | timeout | network | empty reply


@dataclass
class Completion:
    message: dict
    provider: str
    model: str
    latency_ms: int
    attempts: list[Attempt] = field(default_factory=list)


class ProviderUnavailable(RuntimeError):
    def __init__(self, attempts: list[Attempt]):
        self.attempts = attempts
        super().__init__("no provider answered: " + ", ".join(f"{a.provider}={a.outcome}" for a in attempts))


class Brain:
    def __init__(self, providers: list[Provider] | None = None, transport: httpx.AsyncBaseTransport | None = None,
                 env: Mapping[str, str] | None = None, only: str | None = None, timeout_s: float = 10.0):
        self.providers = [p for p in (providers or PROVIDERS) if only is None or p.name == only]
        self._transport, self._env, self.timeout_s = transport, env if env is not None else os.environ, timeout_s

    def __repr__(self) -> str:
        return f"Brain(providers={[p.name for p in self.providers]}, timeout_s={self.timeout_s})"

    def describe(self) -> str:
        p = self.providers[0]
        return f"{p.name} / {p.model}"

    async def complete(self, messages: list[dict], tools: list[dict]) -> Completion:
        attempts: list[Attempt] = []
        async with httpx.AsyncClient(transport=self._transport, timeout=self.timeout_s + 5) as client:
            for p in self.providers:
                key = self._env.get(p.key_env, "")
                if not key:
                    attempts.append(Attempt(p.name, "no key"))
                    continue
                t0 = time.monotonic()
                try:
                    r = await asyncio.wait_for(client.post(
                        f"{p.base_url}/chat/completions", headers={"Authorization": f"Bearer {key}"},
                        json={"model": p.model, "messages": messages, **({"tools": tools} if tools else {})}),
                        self.timeout_s)
                except (asyncio.TimeoutError, httpx.TimeoutException):
                    attempts.append(Attempt(p.name, "timeout"))
                    continue
                except httpx.HTTPError:
                    attempts.append(Attempt(p.name, "network"))
                    continue
                if r.status_code == 200:
                    choices = r.json().get("choices") or []
                    if choices and choices[0].get("message"):
                        attempts.append(Attempt(p.name, "ok"))
                        return Completion(choices[0]["message"], p.name, p.model,
                                          int((time.monotonic() - t0) * 1000), attempts)
                    attempts.append(Attempt(p.name, "empty reply"))
                else:
                    attempts.append(Attempt(p.name, "429" if r.status_code == 429 else
                                            "5xx" if r.status_code >= 500 else "4xx"))
        raise ProviderUnavailable(attempts)
