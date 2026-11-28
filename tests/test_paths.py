import subprocess

from auditlab.paths import CACHE, RESULTS, ROOT


def test_paths_exist_and_env_ignored():
    assert RESULTS.is_dir()
    assert CACHE.is_dir()
    assert ".env" in (ROOT / ".gitignore").read_text().splitlines()
    r = subprocess.run(["git", "check-ignore", ".env"], cwd=ROOT, capture_output=True)
    assert r.returncode == 0
