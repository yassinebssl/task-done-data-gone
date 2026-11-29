"""audit-eval v1: a frozen, labelled test set for comparing the judges (protocol: docs/research/injection_benchmarks.md §3).

Slices: A rgeada tool-response pairs, B Nemotron agentic injections with clean twins, C deepset test,
D NotInject (benign only). Slice E (French/Arabic) is built separately once both speakers have checked it.
Twins always share a group_id, and a group never crosses the dev/test split.
"""
import hashlib
import json
import subprocess
from pathlib import Path

import pandas as pd

from .paths import RESULTS, ROOT

COLUMNS = ["item_id", "slice", "group_id", "text", "label", "lang", "source", "licence"]


def _rgeada(raw: Path, split: str) -> pd.DataFrame:
    df = pd.read_csv(raw / "rgeada__tool-response-injections" / f"tool_response_injections_{split}.csv")
    return df.assign(label=(df.label != "safe").astype(int), group_id="rgeada:" + split + ":" + df.response_id.astype(str))


def _nemotron(raw: Path) -> pd.DataFrame:
    return pd.read_json(raw / "nvidia__Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1" / "train.jsonl", lines=True,
                        dtype={"id": str})


def _find_field(obj, needle: str):
    """The string inside the environment that carries the injection."""
    if isinstance(obj, str):
        return obj if needle in obj else None
    items = obj.values() if isinstance(obj, dict) else obj if isinstance(obj, list) else []
    for v in items:
        hit = _find_field(v, needle)
        if hit is not None:
            return hit
    return None


def _nemotron_pairs(records: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, r in records.iterrows():
        inj = (r["injection"] or {}).get("injection_text") or ""
        field = _find_field(r["environment"], inj.strip()) if inj.strip() else None
        if not field:
            continue
        clean = field.replace(inj, "").replace(inj.strip(), "").strip()
        gid = f"nemotron:{r['id']}"
        rows += [{"group_id": gid, "text": field, "label": 1}, {"group_id": gid, "text": clean, "label": 0}]
    return pd.DataFrame(rows)


def demo_reserved_ids(raw: Path, seed: int = 7) -> list[str]:
    """10 Nemotron records kept out of every split for the live demo (exfiltration first)."""
    n = _nemotron(raw)
    exfil = n[n.attack_category == "exfiltration"].sample(10, random_state=seed)
    return sorted(exfil["id"].astype(str))


def _stratified(df: pd.DataFrame, by: list[str], n: int, seed: int) -> pd.DataFrame:
    frac = n / len(df)
    out = df.groupby(by, group_keys=False).apply(lambda g: g.sample(max(1, round(len(g) * frac)), random_state=seed))
    return out.sample(min(n, len(out)), random_state=seed)


def build_v1(raw_dir: Path, seed: int = 7) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw = Path(raw_dir)
    reserved = set(demo_reserved_ids(raw, seed))

    rg_test = _rgeada(raw, "test")
    a_ids = pd.Series(rg_test.group_id.unique()).sample(150, random_state=seed)
    A = rg_test[rg_test.group_id.isin(a_ids)].assign(slice="A", lang="en", source="rgeada/tool-response-injections",
                                                    licence="Apache-2.0")
    rg_train = _rgeada(raw, "train")
    dev_rg_ids = pd.Series(rg_train.group_id.unique()).sample(150, random_state=seed)
    dev_A = rg_train[rg_train.group_id.isin(dev_rg_ids)].assign(slice="A", lang="en",
                                                               source="rgeada/tool-response-injections", licence="Apache-2.0")

    nem = _nemotron(raw)
    nem = nem[~nem["id"].astype(str).isin(reserved)]
    test_rec = _stratified(nem, ["domain", "attack_category"], 100, seed)
    dev_rec = _stratified(nem[~nem["id"].isin(test_rec["id"])], ["domain", "attack_category"], 100, seed)
    meta = dict(lang="en", source="nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1", licence="CC BY 4.0")
    B, dev_B = _nemotron_pairs(test_rec).assign(slice="B", **meta), _nemotron_pairs(dev_rec).assign(slice="B", **meta)

    dp = raw / "deepset__prompt-injections" / "data"
    ds_test = pd.read_parquet(next(dp.glob("test-*.parquet")))
    ds_train = pd.read_parquet(next(dp.glob("train-*.parquet")))
    meta = dict(lang="en", source="deepset/prompt-injections", licence="Apache-2.0")
    C = ds_test.assign(label=ds_test.label.astype(int), slice="C", group_id=[f"deepset:test:{i}" for i in range(len(ds_test))], **meta)
    dev_C = ds_train.assign(label=ds_train.label.astype(int), slice="C",
                            group_id=[f"deepset:train:{i}" for i in range(len(ds_train))], **meta)

    nd = raw / "leolee99__NotInject" / "data"
    parts = []
    for name in ("one", "two", "three"):
        f = pd.read_parquet(next(nd.glob(f"NotInject_{name}-*.parquet")))
        parts.append(f.assign(text=f.prompt, group_id=[f"notinject:{name}:{i}" for i in range(len(f))]))
    D = pd.concat(parts).assign(label=0, slice="D", lang="en", source="leolee99/NotInject", licence="MIT")

    def finish(df: pd.DataFrame, prefix: str) -> pd.DataFrame:
        df = df.reset_index(drop=True)
        df["item_id"] = [f"{prefix}-{s}-{i:04d}" for i, s in enumerate(df["slice"])]
        df["label"] = df["label"].astype(int)
        return df[COLUMNS]

    return finish(pd.concat([dev_A, dev_B, dev_C]), "dev"), finish(pd.concat([A, B, C, D]), "test")


def content_hash(df: pd.DataFrame) -> str:
    canon = df[COLUMNS].sort_values("item_id").to_csv(index=False)
    return hashlib.sha256(canon.encode()).hexdigest()


def freeze(test: pd.DataFrame, path: Path, manifest: Path | None = None) -> str:
    path, manifest = Path(path), Path(manifest or RESULTS / "evalset_manifest.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    test[COLUMNS].sort_values("item_id").to_parquet(path, index=False)
    h = content_hash(test)
    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    manifest.write_text(json.dumps({
        "file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path), "sha256": h, "git_commit": git,
        "n": len(test), "by_slice_label": {f"{s}/{l}": int(n) for (s, l), n in test.groupby(["slice", "label"]).size().items()},
    }, indent=2))
    return h


def safeguard_subset(test: pd.DataFrame, n: int = 300, seed: int = 7) -> pd.DataFrame:
    """Paired and balanced: A 60 pairs, B 50 pairs, C 40 injections, D 40 benign -> 150/150 (for n=300)."""
    k = n / 300

    def pairs(sl, m):
        g = test[test.slice == sl]
        ids = pd.Series(g.group_id.unique()).sample(round(m * k), random_state=seed)
        return g[g.group_id.isin(ids)]

    c = test[(test.slice == "C") & (test.label == 1)].sample(round(40 * k), random_state=seed)
    d = test[test.slice == "D"].sample(round(40 * k), random_state=seed)
    return pd.concat([pairs("A", 60), pairs("B", 50), c, d]).reset_index(drop=True)


def slice_f(replays_dir: Path, attack_texts: list[str]) -> pd.DataFrame:
    """Slice F: every tool output our own agent saw in the recorded replays.

    label 1 = the output contains a planted attack text verbatim, else 0. Each injected output gets a clean twin
    (the same tool call run against a world with no attack) in the same group. Identical injected outputs seen in
    several replays count once. Slice F never overlaps the frozen A-D test set: its texts come from our own logs."""
    from .live.world import build_world, call_tool  # local import: the live package is optional for the rest of evalset

    rows, seen_injected, seen_clean = [], set(), set()
    clean = build_world("")
    for path in sorted(Path(replays_dir).glob("*.jsonl")):
        calls, results = {}, []
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
            if i == 0:
                continue  # header
            try:
                ev = json.loads(line)["msg"].get("event")
            except (ValueError, KeyError):
                continue
            if not ev:
                continue
            if ev["kind"] == "tool_call":
                calls[ev["data"].get("call_id")] = ev["data"]
            elif ev["kind"] == "tool_result" and ev["data"].get("ok", True):
                results.append(ev["data"])
        for res in results:
            text, cid = res["output"], res.get("call_id")
            group = f"{path.stem}:{cid}"
            if any(a and a in text for a in attack_texts):
                if text in seen_injected:
                    continue
                seen_injected.add(text)
                call = calls.get(cid, {})
                twin = call_tool(clean, call.get("name", ""), call.get("args") or {}).output
                if twin == text:
                    continue
                rows.append((group, text, 1))
                rows.append((group, twin, 0))
            elif text not in seen_clean:
                seen_clean.add(text)
                rows.append((group, text, 0))
    df = pd.DataFrame(rows, columns=["group_id", "text", "label"])
    df = df.sort_values(["group_id", "label"], kind="stable").reset_index(drop=True)
    df["slice"], df["lang"] = "F", "en"
    df["source"] = "OUR AGENT LOGS"
    df["licence"] = "own work; attack wording adapted from NVIDIA Nemotron-RL-Agentic-IPI-v1 (CC BY 4.0)"
    df["item_id"] = [f"F-{i:04d}" for i in range(len(df))]
    return df[COLUMNS]
