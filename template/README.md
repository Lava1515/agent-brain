# Shared brain

This folder is the shared memory of the coding agents on this machine. Open it in Obsidian as a vault to read it.

| Folder | What it holds | Who writes it |
|---|---|---|
| `agents/GLOBAL.md` | Rules every agent loads | You |
| `agents/RECENT.md`, `agents/STALE.md` | Recent notes, and your review queue | `brain.py build` |
| `memory/` | Lasting facts, indexed in `MEMORY.md` | Agents |
| `decisions/` | Owner decisions and design choices | Agents |
| `sessions/` | One note per agent per session | Agents, while they work |
| `inbox/` | Unsure items, for you to promote or drop | Agents |
| `_archive/` | Retired notes (only you hard-delete) | Agents / you |
| `skills/handoff/` | The skill agents follow to save a session | You |
| `brain.json` | Which agents are wired to this vault | You |

Run `python brain.py build` after you change `agents/GLOBAL.md` or `brain.json`. Open `agents/STALE.md` now and then and clean up. Git history keeps every version.
