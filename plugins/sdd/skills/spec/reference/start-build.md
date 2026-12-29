# Starting the build

The build runs in its own session, so it starts with a clean context and with the spec as its definition of done. It is
a full background session of Claude Code, not a subagent, because a subagent cannot ask the user anything.

1. From the worktree, run once the `start_build.py` command the skill gives, with the spec path relative to the
   worktree and the model and effort of the plan's `Build:` line. It launches `claude --bg` in auto mode, and only for an
   approved spec in a linked worktree.
2. `started: <id>`: when `SendMessage` offers `notify_when_idle`, use it once, with no message, addressed to the name
   printed after `continue in:` (the id does not work). It is an extra: it may arrive late or never, and it does not
   come while the build waits for an answer, so never promise it. Skip it without comment if it is not offered or fails.
3. Then end the turn with the block of the next section, and nothing after it.
4. `already open:`: the build is running. Start nothing; end the turn with the same block, without its first line.
5. `not started: <reason>`, or the command was denied: say that the build has not started and why, and give the line
   the script printed after `by hand:`, to run in another terminal: the conversation continues there. If it printed
   none, the line is:

   ```
   cd <worktree path> && claude --permission-mode auto --model <model> --effort <effort> "/sdd:build <spec path>"
   ```

   Do not launch it any other way, and do not build in this session. `/clear` and then `/sdd:build <spec path>`, typed by
   the user, also works, on this session's model and effort.

## Where the conversation continues

In the build's session, and only there: it has the code, the decisions and the pull request, and an answer passed on
from another session does not count as the user's. The session that started it is finished. Close it with this block, in
the user's language, with the name and the id the script printed:

```
The build of `<area>/<slug>` is running (<model>, <effort>).

➜ Continue in the session `<name>`. It will ask you its questions there and give you <the pull request | the result>.
   To open it: press ← with the prompt empty, pick `<name>` and press Enter.
   From another terminal: claude attach <id>

You have nothing to do now. When the build needs you, the footer of this screen counts it (`← N agents`).
Nothing is pending here. If you close or delete this session, keep the worktree: the build uses it.
```

`the result` is for `Delivery: local`. With several change specs:

- add the order after the first line: `1 of 3: billing/refunds → reports/refunds → api/refunds`;
- for every build but the last, end the `➜` line with "and, when it ends, name the session of the next build".

Name one session only, and do not offer other ways to follow the build.

After the block, in the session that started the build:

- The user writes about the build (a question, a change, an answer): do not act on it, look up its state or pass it on.
  Say that it goes in the build's session and repeat the block from the `➜` line to `claude attach`.
- The idle notice arrives: say that `<name>` stopped, not that it finished, and repeat the same lines.
- The user asks for other work: suggest a new session for it.
- Leave the worktree alone: the build owns its files.
