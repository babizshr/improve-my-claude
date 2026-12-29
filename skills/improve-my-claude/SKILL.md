---
name: improve-my-claude
description: Weekly review of the user's own Claude Code sessions. Finds wasted tokens, things the user had to repeat, pasted secrets, redo loops and hand-repeated workflows, then proposes up to 5 fixes (CLAUDE.md lines, memories, new skills, habits) and applies only the ones the user approves. Use when the user runs /improve-my-claude, says "improve my claude" or "weekly claude check", or the SessionStart reminder says the check is due and the user says yes.
---

# improve-my-claude

State lives in `~/.claude/improve-my-claude/`: `last-run` (date), `log.md` (every past suggestion and its outcome), `backups/<date>/`.

## 1. Gather (keep it cheap)
1. Run `python3 <this skill's base directory>/scan.py --days 7` (use `--days 30` on the very first run, when `last-run` does not exist). The output is your main evidence; do not open raw session `.jsonl` files unless one finding needs a closer look.
2. Read `~/.claude/improve-my-claude/log.md` if it exists. Never re-suggest something marked `rejected` unless the evidence got clearly worse; never re-suggest something `applied`.
3. Read `~/.claude/CLAUDE.md` (and files it `@`-imports) plus the `CLAUDE.md` of each project in the scan, so you don't propose what is already written.

## 2. Find (rank by time or tokens saved)
Look for, in this order:
1. **Pasted secrets** (scan's secrets section). Always first. Say which project and date, never the value. Fix: rotate it, use placeholders next time.
2. **Huge sessions**: several compactions or the top cache-token rows. Usually one session doing many unrelated tasks. Fix is a habit, or a project skill so each task fits a fresh session.
3. **Things said more than once** across prompts or projects: environment facts (tools, ports, hosting), model choice, design system, coding preferences. Fix: one line in global or project `CLAUDE.md`.
4. **Corrections and redo loops**: "not correct", "still not getting", "looks like a beginner", the same error pasted twice. Fix: a `CLAUDE.md` rule that prevents it, or a pre-build step (reference screenshot, `/grilling`).
5. **Workflows done by hand 3+ times** (same prompt shape repeated). Fix: a project skill in `<project>/.claude/skills/<name>/SKILL.md`.
6. **Active projects with no CLAUDE.md** (scan column `NO`). Fix: offer `/init` in that project. Don't write it from here.

Skip anything with only one weak data point. Fewer, sure fixes beat many guesses.

## 3. Propose
Show at most 5, most valuable first:

| # | Problem (evidence) | Fix | Where | Saves |
|---|---|---|---|---|

Under the table, give the exact text for every file change (the lines to add, or the full SKILL.md for a new skill). Then ask: **"Apply which? all / 1,3 / skip"**. Do not change anything before the answer.

## 4. Apply only what was approved
1. Copy each file to `~/.claude/improve-my-claude/backups/<YYYY-MM-DD>/` (keep its path, e.g. `code/my-app/CLAUDE.md`) before the first edit.
2. Add lines in the existing section that fits, matching the file's style. Don't delete or reword existing lines unless the user approved that exact change.
3. A project `CLAUDE.md` is usually committed to git. Mention that, but don't commit.
4. Habit-only fixes (e.g. "start a new session per feature") change no file: just log them.

## 5. Record
Append to `log.md`:
```
## YYYY-MM-DD
- applied: <one line> (<file>)
- rejected: <one line>
- habit: <one line>
```
Write today's date to `last-run` even when the user picked `skip`, so the reminder waits another week.

End with one line: what changed and where the backups are.
