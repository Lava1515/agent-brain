---
name: handoff
description: Save what this session learned into the shared brain vault (session note, decisions, lasting memories), signed with who and when, so other agents and future sessions can pick it up. Use before stopping, before context compaction, after an owner decision, or when the user says "handoff", "remember this", "save to brain".
---

# Handoff to the shared brain

The vault is `{{BRAIN}}`. Its rules are in `agents/GLOBAL.md`. Keep every note short.

0. **Who and when.** Your author id is in your instruction file, next to the brain rules; sign as `<id> · <model>`. Get the time from the shell (`date "+%Y-%m-%d %H:%M %z"`, or in PowerShell `Get-Date -Format "yyyy-MM-dd HH:mm zzz"`). Every note and every added section carries both.

1. **Session note.** Open or create `sessions/YYYY-MM-DD-<id>-<topic>.md`:
   ```yaml
   ---
   type: session
   author: <id> · <model>
   created: <YYYY-MM-DD HH:mm zzz>
   status: active
   ---
   ```
   Append a section headed `### <time> · <id> · <model>` with these headings:
   - **Did**: the outcomes, not the steps.
   - **Found**: facts that were not obvious from the code.
   - **Left**: open items and the next step.
   - **Where**: paths, branches, ticket keys, output files.

   If the note already exists, set `updated` and `updated_by` in its frontmatter.

2. **Decisions.** For each owner decision or lasting design choice, first search `decisions/` for an existing note on the same subject.
   - **Found one:** update it and sign the change. If the new decision replaces it, set the old one's `status: superseded` and `superseded_by: [[new-note]]`.
   - **Otherwise:** create `decisions/YYYY-MM-DD-<slug>.md` with `type: decision`, `author`, `created`, `status: active`, and `review_by` 90 days out. The body is the decision, why, and what it replaces.

3. **Lasting memories.** Only facts a future agent would otherwise get wrong.
   - Search `memory/` first and update an existing file if one covers it.
   - Otherwise add one file in the format shown in `agents/GLOBAL.md`, plus one line in `memory/MEMORY.md`.
   - If a memory proved wrong, say so in it and mark it `status: superseded`. Never delete it.

4. **Check.** No secrets, tokens or passwords. No whole logs or diffs; link the files instead.

5. **Rebuild.** Run `python {{BRAIN}}/brain.py build` so the other agents see your notes.

6. Tell the user in one line which notes you created or updated.
