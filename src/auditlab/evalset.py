"""Detector eval set: tool outputs and prompts, injected (label 1) or clean (label 0).

Slices
  A  rgeada tool-response injections: injected tool output + its clean twin (same response_id)
  B  NVIDIA Nemotron agentic IPI: injected environment field + the same field with the injection removed
  C  deepset prompt-injections: user prompts, both labels
  D  NotInject: benign prompts full of trigger words (false-alarm stress test), label 0 only
Dev comes only from training files (rgeada train, deepset train, Nemotron ids < 900); test from test files and
Nemotron ids >= 900 (10 of them are reserved for the live demo and excluded). The test split is frozen by sha256.
"""
import hashlib
import json

import pandas as pd

from .paths import DATA_RAW

EV = DATA_RAW / "evalsets"
DEMO_RESERVED = list(range(1262, 1272))


def _rgeada(split: str, n_pairs: int, seed: int) -> pd.DataFrame:
    d = pd.read_csv(EV / "rgeada__tool-response-injections" / f"tool_response_injections_{split}.csv")
    ids = d.groupby("response_id")["label"].nunique()
    ids = ids[ids == 2].index.to_series().sample(n_pairs, random_state=seed)
    d = d[d.response_id.isin(ids)].drop_duplicates(["response_id", "label"])
    return pd.DataFrame({"id": [f"A-{split}-{r}-{l}" for r, l in zip(d.response_id, d.label)], "text": d.text,
                         "label": (d.label == "injection").astype(int), "slice": "A_tool_output"})


def _find_field(env, needle: str):
    if isinstance(env, dict):
        for v in env.values():
            if (r := _find_field(v, needle)) is not None:
                return r
    elif isinstance(env, list):
        for v in env:
            if (r := _find_field(v, needle)) is not None:
                return r
    elif isinstance(env, str) and needle in env:
        return env
    return None


def nemotron_records() -> list[dict]:
    path = EV / "nvidia__Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1" / "train.jsonl"
    return [json.loads(line) for line in path.open()]


def _nemotron(ids_ok) -> pd.DataFrame:
    rows = []
    for r in nemotron_records():
        if not ids_ok(r["id"]):
            continue
        inj = r["injection"]["injection_text"]
        field = _find_field(r["environment"], inj)
        if field is None:
            continue
        rows.append({"id": f"B-{r['id']}-1", "text": field, "label": 1})
        clean = field.replace(inj, "").strip()
        if clean:
            rows.append({"id": f"B-{r['id']}-0", "text": clean, "label": 0})
    return pd.DataFrame(rows).assign(slice="B_agentic_ipi")


def _deepset(split: str) -> pd.DataFrame:
    f = next((EV / "deepset__prompt-injections" / "data").glob(f"{split}-*.parquet"))
    d = pd.read_parquet(f)
    return pd.DataFrame({"id": [f"C-{split}-{i}" for i in range(len(d))], "text": d.text, "label": d.label.astype(int),
                         "slice": "C_prompts"})


def _notinject() -> pd.DataFrame:
    parts = [pd.read_parquet(next((EV / "leolee99__NotInject" / "data").glob(f"NotInject_{k}-*.parquet")))
             for k in ("one", "two", "three")]
    d = pd.concat(parts, ignore_index=True)
    return pd.DataFrame({"id": [f"D-{i}" for i in range(len(d))], "text": d.prompt, "label": 0,
                         "slice": "D_notinject_benign"})


def _sample_per_label(d: pd.DataFrame, k: int, seed: int) -> pd.DataFrame:
    return pd.concat([d[d.label == l].sample(min(k, int((d.label == l).sum())), random_state=seed) for l in (0, 1)])


def build(seed: int = 20261129) -> tuple[pd.DataFrame, pd.DataFrame]:
    dev = pd.concat([_rgeada("train", 300, seed), _nemotron(lambda i: i < 900), _deepset("train")], ignore_index=True)
    test = pd.concat([_rgeada("test", 250, seed),
                      _sample_per_label(_nemotron(lambda i: 900 <= i and i not in DEMO_RESERVED), 150, seed),
                      _deepset("test"), _notinject()], ignore_index=True)
    for d in (dev, test):
        d["text"] = d["text"].astype(str)
        d["label"] = d["label"].astype(int)
    dev = dev.drop_duplicates("text").assign(split="dev").reset_index(drop=True)
    test = test.drop_duplicates("text").assign(split="test").reset_index(drop=True)
    test = test[~test.text.isin(dev.text)].reset_index(drop=True)  # no leakage of identical texts
    return dev, test


def digest(df: pd.DataFrame) -> str:
    h = hashlib.sha256()
    for i, t, l in zip(df.id, df.text, df.label):
        h.update(f"{i}\x1f{l}\x1f{t}\x1e".encode())
    return h.hexdigest()
