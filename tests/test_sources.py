import datetime as dt
import json

from auditlab import sources


def test_register_and_render(tmp_path, monkeypatch):
    reg = tmp_path / "sources.json"
    monkeypatch.setattr(sources, "REGISTRY", reg)
    f = tmp_path / "a.txt"
    f.write_text("hello")
    sources.register("Demo set", "https://example.org/demo", "CC BY 4.0", "v1", [f])
    sources.register("Demo set", "https://example.org/demo", "CC BY 4.0", "v2", [f])
    data = json.loads(reg.read_text())
    assert len(data) == 1
    entry = data["Demo set"]
    assert entry["version"] == "v2"
    assert entry["files"][0]["sha256"] == "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    dt.date.fromisoformat(entry["accessed"])
    md = sources.render_markdown()
    assert "Demo set" in md and "CC BY 4.0" in md and "https://example.org/demo" in md
    assert "Attribution" in md  # CC BY needs an attribution line
