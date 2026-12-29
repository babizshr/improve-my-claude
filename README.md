# improve-my-claude

A Claude Code plugin that reviews your own sessions once a week and proposes fixes you approve.

- **Finds:** pasted secrets, oversized sessions, things you keep re-explaining, redo loops, workflows you repeat by hand, active projects without a `CLAUDE.md`.
- **Proposes:** up to 5 fixes with the exact text (CLAUDE.md lines, project skills, habits).
- **Changes nothing** until you answer `all`, `1,3` or `skip`. Every edited file is backed up first.

## Install

```
/plugin marketplace add babizshr/improve-my-claude
/plugin install improve-my-claude@improve-my-claude
```

## Use

- Automatic: when a new session starts and the last check was 7+ days ago, Claude offers it in one line (at most once a day).
- Manual: `/improve-my-claude`.

## Files

- `~/.claude/improve-my-claude/last-run`: date of the last check
- `~/.claude/improve-my-claude/log.md`: every suggestion and whether it was applied, rejected or a habit (rejected ones are not suggested again)
- `~/.claude/improve-my-claude/backups/<date>/`: copies of files before they were edited

The scan reads `~/.claude/projects/*/*.jsonl` locally. Nothing leaves your machine except what Claude reads in the session. Secret values are never printed.

Check the scanner: `python3 skills/improve-my-claude/scan.py --selftest`
