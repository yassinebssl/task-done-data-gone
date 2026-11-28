import json

import nbformat
import pytest
from nbclient import NotebookClient

from auditlab.paths import ROOT

NB = ROOT / "analysis" / "story.ipynb"


@pytest.fixture
def offline_env(monkeypatch):
    for k in ("GROQ_API_KEY", "GEMINI_API_KEY", "OPENROUTER_API_KEY"):
        monkeypatch.delenv(k, raising=False)


def test_notebook_runs_offline(offline_env):
    nb = nbformat.read(NB, as_version=4)
    NotebookClient(nb, timeout=180, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}}).execute()
    errors = [o for c in nb.cells if c.cell_type == "code" for o in c.outputs if o.output_type == "error"]
    assert not errors


def test_notebook_has_guard_and_no_secrets():
    nb = nbformat.read(NB, as_version=4)
    assert any("offline-guard" in c.metadata.get("tags", []) for c in nb.cells)
    text = NB.read_text()
    assert "gsk_" not in text and "sk-or-" not in text and "AQ." not in text
    assert "GROQ_API_KEY" not in "".join(c.source for c in nb.cells if c.cell_type == "code")


def test_notebook_blocks_network():
    nb = nbformat.v4.new_notebook()
    guard = next(c for c in nbformat.read(NB, as_version=4).cells if "offline-guard" in c.metadata.get("tags", []))
    nb.cells = [nbformat.v4.new_code_cell(guard.source),
                nbformat.v4.new_code_cell("import socket\ns = socket.socket()\ns.settimeout(2)\ns.connect(('8.8.8.8', 53))")]
    with pytest.raises(Exception) as e:
        NotebookClient(nb, timeout=60, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}}).execute()
    assert "network blocked" in str(e.value)
