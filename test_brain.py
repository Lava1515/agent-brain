"""Self-check: python test_brain.py. Builds a throwaway vault next to this file and wires two fake agents."""
import json
import os
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

import brain

tmp = Path(tempfile.mkdtemp(dir=Path(__file__).parent, prefix="tmp-test-"))
try:
    vault, home = tmp / "vault", tmp / "home"
    bare = tmp / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    brain.init(vault, remote=str(bare))
    (home / "a").mkdir(parents=True)
    (home / "b").mkdir()
    (home / "a" / "AGENTS.md").write_text("# my own rules\n", "utf-8")
    (home / "b" / "settings.json").write_text(json.dumps(
        {"model": "x", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo mine"}]}]}}), "utf-8")
    (vault / "brain.json").write_text(json.dumps({"agents": [
        {"id": "one", "file": str(home / "a" / "AGENTS.md"), "skills": str(home / "a" / "skills")},
        {"id": "two", "file": str(home / "b" / "CLAUDE.md"), "import": True, "hooks": str(home / "b" / "settings.json")},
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
    assert f"@{vault.as_posix()}/agents/GLOBAL.md" in b, b
    assert vault.as_posix() in (home / "a" / "skills" / "handoff" / "SKILL.md").read_text("utf-8")
    assert not (home / "not-installed").exists()
    settings = json.loads((home / "b" / "settings.json").read_text("utf-8"))
    stop = [h for g in settings["hooks"]["Stop"] for h in g["hooks"]]
    assert settings["model"] == "x" and stop[0]["command"] == "echo mine", settings  # the owner's settings are kept
    assert len(stop) == 2 and stop[1]["async"] is True and "brain.py" in stop[1]["command"], stop  # ours, once
    assert len(settings["hooks"]["SessionStart"]) == 1, settings

    # a second PC: clone to another folder, build there, and a note written on the first PC arrives
    vault2 = tmp / "pc2" / "brain"
    subprocess.run(["git", "clone", "-q", str(bare), str(vault2)], check=True)
    brain.build(vault2)
    assert "Demo session" in (vault2 / "agents" / "RECENT.md").read_text("utf-8")
    (vault / "sessions" / "2026-01-09-one-later.md").write_text(
        "---\ntype: session\nauthor: one · model-x\ncreated: 2026-01-09 09:00 +02:00\n---\n# Later session\n", "utf-8")
    brain.build(vault)
    brain.build(vault2)
    assert "Later session" in (vault2 / "agents" / "RECENT.md").read_text("utf-8")
    skill = (home / "a" / "skills" / "handoff" / "SKILL.md").read_text("utf-8")
    assert vault2.as_posix() in skill and "{{BRAIN}}" not in skill, skill  # the path follows the PC that built last
    print("ok")
finally:
    def writable(func, path, _):  # git marks its object files read-only on Windows
        os.chmod(path, stat.S_IWRITE)
        func(path)
    shutil.rmtree(tmp, onerror=writable)
