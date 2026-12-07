"""Self-check: python test_brain.py. Builds a throwaway vault next to this file and wires two fake agents."""
import json
import os
import shutil
import stat
import tempfile
from pathlib import Path

import brain

tmp = Path(tempfile.mkdtemp(dir=Path(__file__).parent, prefix="tmp-test-"))
try:
    vault, home = tmp / "vault", tmp / "home"
    brain.init(vault)
    (home / "a").mkdir(parents=True)
    (home / "b").mkdir()
    (home / "a" / "AGENTS.md").write_text("# my own rules\n", "utf-8")
    (vault / "brain.json").write_text(json.dumps({"agents": [
        {"id": "one", "file": str(home / "a" / "AGENTS.md"), "skills": str(home / "a" / "skills")},
        {"id": "two", "file": str(home / "b" / "CLAUDE.md"), "import": True},
        {"id": "absent", "file": str(home / "not-installed" / "AGENTS.md")},
    ]}), "utf-8")
    (vault / "sessions" / "2026-01-08-one-demo.md").write_text(
        "---\ntype: session\nauthor: one · model-x\ncreated: 2026-01-08 10:42 +02:00\nstatus: active\n---\n# Demo session\n", "utf-8")
    (vault / "memory" / "orphan.md").write_text("---\nname: orphan\n---\nfact\n", "utf-8")

    brain.build(vault)
    brain.build(vault)  # a second build must not add a second block

    recent = (vault / "agents" / "RECENT.md").read_text("utf-8")
    assert "Demo session" in recent and "one · model-x" in recent, recent
    assert "[orphan](memory/orphan.md)" in (vault / "agents" / "STALE.md").read_text("utf-8")
    a = (home / "a" / "AGENTS.md").read_text("utf-8")
    assert a.startswith("# my own rules") and a.count(brain.START) == 1 and "Demo session" in a and "`one`" in a, a
    b = (home / "b" / "CLAUDE.md").read_text("utf-8")
    assert f"@{vault.as_posix()}/agents/GLOBAL.md" in b and "{{BRAIN}}" not in b, b
    assert vault.as_posix() in (home / "a" / "skills" / "handoff" / "SKILL.md").read_text("utf-8")
    assert not (home / "not-installed").exists()
    print("ok")
finally:
    def writable(func, path, _):  # git marks its object files read-only on Windows
        os.chmod(path, stat.S_IWRITE)
        func(path)
    shutil.rmtree(tmp, onerror=writable)
