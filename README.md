# agent-brain

One shared memory for every coding agent on your machine: Claude Code, Codex, opencode (with any model, GLM included), Gemini CLI, or anything else that reads an instruction file.

The brain is a folder of plain markdown. Agents read it at the start of a session and write to it while they work: session notes, your decisions, and lasting facts, each signed with who wrote it and when. You read and tidy it in Obsidian. There is no server, no database and no API key.

## What you need

| Thing | Why | Needed? |
|---|---|---|
| Python 3.9 or newer | runs `brain.py` (standard library only, nothing to `pip install`) | yes |
| git | every build commits a snapshot of the vault, which is your undo log | yes |
| [Obsidian](https://obsidian.md) | to read the vault comfortably: links, search, graph | optional; any editor works |
| At least one agent | Claude Code, Codex, opencode, Gemini CLI, ... | yes |

Works on Windows, macOS and Linux.

## Install

```sh
git clone https://github.com/Lava1515/agent-brain
cd agent-brain
python brain.py init ~/brain          # any empty or new folder
```

Then:

1. Open `~/brain/brain.json` and keep the agents you use (see below).
2. Open `~/brain/agents/GLOBAL.md` and add your own standing rules at the bottom. This file is what every agent is told.
3. Run `python ~/brain/brain.py build`.
4. In Obsidian: **Open folder as vault** and pick `~/brain`.

The vault is self-contained after `init` (it gets its own copy of `brain.py`), so you can delete the clone.

## What `build` does

- Rebuilds `agents/RECENT.md`: decisions and session notes from the last 14 days.
- Rebuilds `agents/STALE.md`: your review queue (notes past their review date, superseded notes, old sessions, memory files missing from the index).
- Wires every agent in `brain.json` (next section).
- Commits a git snapshot of the vault.

It never deletes or moves a note. Run it after you edit `GLOBAL.md` or `brain.json`. The handoff skill tells agents to run it when they finish, so most of the time you do not have to. To also run it on a schedule:

```sh
# Linux / macOS, hourly (crontab -e)
0 * * * * python3 ~/brain/brain.py build

# Windows, hourly
schtasks /Create /TN "Brain build" /SC HOURLY /TR "python C:\path\to\brain\brain.py build"
```

## How agents are wired

`brain.json` lists the agents:

```json
{
  "recent_days": 14,
  "agents": [
    { "id": "claude", "file": "~/.claude/CLAUDE.md", "import": true, "skills": "~/.claude/skills" },
    { "id": "codex", "file": "~/.codex/AGENTS.md" },
    { "id": "opencode", "file": "~/.config/opencode/AGENTS.md" },
    { "id": "gemini", "file": "~/.gemini/GEMINI.md" }
  ]
}
```

| Key | Meaning |
|---|---|
| `id` | The name the agent signs its notes with. Use one id per agent or per account, for example `opencode-glm`. |
| `file` | The agent's global instruction file, the one it loads in every session. |
| `import` | `true` for agents that can import other files with `@path` (Claude Code). The block then holds two import lines and stays current without a rebuild. |
| `skills` | Optional. A folder where the agent looks for skills; the vault's `skills/handoff` is copied there. |

For each agent, `build` writes one block between `<!-- BRAIN:START ... -->` and `<!-- BRAIN:END -->` in that file. Everything you wrote outside the block is kept. The block holds the agent's id, the rules from `GLOBAL.md`, the memory index and the recent notes. An agent whose folder does not exist is skipped, so the default list is safe to leave as it is.

**Adding another agent.** Find the file it reads in every session and add a line. Anything that reads `AGENTS.md` works the same way. For one project only, point `file` at that project's `AGENTS.md` instead of the global one.

**Claude Code memory (optional).** To make Claude's built-in memory write into the vault, set this in `~/.claude/settings.json`:

```json
{ "autoMemoryDirectory": "/full/path/to/brain/memory" }
```

**Removing it.** Delete the block from the agent's instruction file and remove the agent's line from `brain.json`.

## What is in the vault

| Path | What it holds | Who writes it |
|---|---|---|
| `agents/GLOBAL.md` | The rules every agent loads | You |
| `agents/RECENT.md`, `agents/STALE.md` | Recent notes, and your review queue | `brain.py build` |
| `memory/` | Lasting facts, one per file, indexed in `MEMORY.md` | Agents |
| `decisions/` | Your decisions and design choices | Agents |
| `sessions/` | One note per agent per session | Agents, while they work |
| `inbox/` | Things an agent was not sure were worth keeping | Agents |
| `_archive/` | Retired notes | Agents and you |
| `skills/handoff/SKILL.md` | The steps an agent follows to save a session | You |
| `brain.json` | Which agents are wired | You |

## Using it day to day

- Work with your agents as usual. They read the brain at the start and write notes as they go.
- Say **"handoff"** or **"save to brain"** before you close a session and the agent writes its session note, decisions and memories.
- When you decide something, say so plainly. The agent records it in `decisions/` and other agents see it in their next session.
- Open `agents/STALE.md` now and then. For each item: move its `review_by` later, mark it `superseded`, or move it to `_archive/`. Agents never delete; only you do.

## Good to know

- Agents load the block when a session starts. A note written by one agent reaches the others in their next session, after a build.
- Never put secrets in the vault. The rules tell agents to name where a secret lives instead.
- The copied digest is cut to a short pointer when it passes 30 KB, because some agents stop reading long instruction files. Keep `MEMORY.md` to one line per fact.
- Notes are text, not commands. The rules tell agents to ask you before acting on a note that asks for something risky.

## Check

`python test_brain.py` builds a throwaway vault and wires two fake agents.

## Licence

MIT
