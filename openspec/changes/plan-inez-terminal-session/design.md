## Proposed interaction

Start a session with an existing saved run, a speaker label and English or
French. The initial workflow uses the pinned offline 4B model. Read one full
question per line, skip blank lines, and print the usual answer and exact
local citations before prompting again. Exit on `/quit` or end of input.
Use the existing dialogue errors for a failed question and allow another
question at the next prompt. An interrupt exits using the CLI's cancellation
status. Invalid startup arguments fail before the loop.

Each question goes through the same local dialogue path as a single `ask`.
The session holds only startup selections. Use a self-contained question on
each line. The selected speaker can recall existing active memories, and
ordinary questions and generated answers leave the memory store unchanged.
Use the existing memory and style commands before starting the session for
this walkthrough. Retain the current per-request model lifecycle and offline
execution boundary.

## Manual acceptance

Prepare the synthetic run and save Corin's “I moved to Lyon.” turn using
the current memory command. Start a session as Mara in English:

~~~sh
python -m soulkiller_text chat --run-id inez-local-001 --profile inez \
  --speaker Mara --language en --local-model-4b
~~~

Type each line below at the question prompt:

1. `What do you collect?` — expect a reply with the exact source passage about
   paper stars.
2. `Where did Corin move?` — expect reported speech and a citation resolving
   to Corin's saved turn.
3. `What is your date of birth?` — expect explicit uncertainty and no model
   call for that question.
4. `/quit` — expect a clean exit.

Use automated terminal input and an injected backend to check the sequence,
a recoverable turn error, exit behavior and unchanged memory. Run the same
synthetic walkthrough offline against Qwen3-4B and record the actual outcomes.

## Offline walkthrough result

A single chat process received the three questions and `/quit` in a
network-disabled devcontainer with the pinned Qwen3-4B model. Inez
answered `I collect paper stars. [S1]` with the exact `inez.txt` excerpt,
then `Corin said: “I moved to Lyon.” [S1]` with the conversation citation
to `demo-move-001`. The birth-date question returned
`I do not know: no matching passage was retrieved.` and `Backend: not_called`.
The process exited successfully after `/quit`; diagnostics recorded exactly
two local generations.
