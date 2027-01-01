## Proposed interaction

Use `/say <turn-id> <statement>` in an existing Inez chat. The turn ID is
explicit so retrying the command can identify the same origin. Treat the
remaining text as one statement, without shell quoting or evaluation.
Apply the existing statement and turn-ID validation. The session's persona
and speaker label supply the attribution. Successful input shows a receipt
with the turn ID and active state. A rejected request shows a safe diagnostic
and keeps the session open. A statement command does not create a question
topic for follow-up resolution.

Use the same capture path as `memory say`. Submit the statement immediately
with no model call. A previously forgotten turn stays inactive on exact
replay, and reusing a turn ID with different text or a different speaker
fails. Memory inspection and removal stay available through the existing
manager commands.

## Manual acceptance

1. Start local chat as Corin and enter `/say demo-chat-move-001 I moved to Lyon.`
   Expect an active receipt without inference. Ask `Where did Corin move?` in
   the same session and check the attributed citation.
2. Restart as Mara. Ask the same question and check that the citation resolves
   to Corin's turn. The local manager can inspect that turn using `memory show`.
3. Forget the turn through `memory forget`. Restart as Corin and replay the
   original `/say` line. The receipt stays inactive. A later question without
   other support abstains.

Use a fresh synthetic turn ID. Automate coverage for the receipt, unchanged
question behavior, malformed commands, conflicting replay and forgotten replay.
Run the attributed recall walkthrough with the pinned Qwen3-4B model offline.
