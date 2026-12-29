#!/bin/bash
# Prints a reminder into the session when the weekly check is due; silent otherwise.
dir="$HOME/.claude/improve-my-claude"; mkdir -p "$dir"
last="$dir/last-run"; nagged="$dir/last-reminder"
[ -f "$last" ] && [ -z "$(find "$last" -mtime +6)" ] && exit 0
# remind at most once a day
[ -f "$nagged" ] && [ -z "$(find "$nagged" -mtime +0)" ] && exit 0
touch "$nagged"
echo "improve-my-claude: the weekly Claude check is due (last run: $(cat "$last" 2>/dev/null || echo never)). After answering the user's first message, add one line offering it: \"Weekly Claude check is due. Run /improve-my-claude now? (about 2 min)\". Run the improve-my-claude skill only if they say yes."
