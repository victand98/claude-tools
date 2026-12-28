# Starting the build

The build runs in its own session, so it starts with a clean context and with the spec as its definition of done. It is
a full background session of Claude Code, not a subagent, because a subagent cannot ask the user anything.

1. From the worktree, run once the `start_build.py` command the skill gives, with the spec path relative to the
   worktree and the model and effort of the plan's `Build:` line. It launches `claude --bg` in auto mode, and only for an
   approved spec in a linked worktree.
2. `started: <id>`: tell the user that the build is running, its model and effort, and how to follow it: `claude agents`
   lists it, `claude attach <id>` opens it, and it shows `Needs input` there when it has a question.
3. When `SendMessage` offers `notify_when_idle`, use it once, with no message, to be told when the session stops.
   Address it by the name in brackets after the id (the change spec's file name): the id does not work.
   When the notice arrives, say in one line what it reports and how to open the session. Skip this step without
   comment if it is not offered or fails.
4. `not started: <reason>`, or the command was denied: give the user the reason and the line the script printed after
   `by hand:`, to run in another terminal. If it printed none, the line is:

   ```
   cd <worktree path> && claude --permission-mode auto --model <model> --effort <effort> "/sdd:build <spec path>"
   ```

   Do not launch it any other way, and do not build in this session. `/clear` and then `/sdd:build <spec path>`, typed by
   the user, also works, on this session's model and effort.

After starting it, leave the worktree alone: the build owns its files.
