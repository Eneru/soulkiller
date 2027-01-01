# Try a sourced answer from the invented Inez persona

Start a terminal session with Inez to try document citations and attributed
recall in one run. The scripted walkthrough also verifies citation resolution. The placement simulation sends the synthetic
prompt to a separate worker process. The optional Qwen3 comparison runs the
pinned models offline. The local memory walkthrough uses explicit statement input.

## 1. Prepare the saved evidence

In a **host WSL terminal opened in Soulkiller**, build and launch the offline
devcontainer. The resource limits also cover the optional Qwen3 experiment.

~~~sh
docker build -t soulkiller-dev .devcontainer
docker run --rm -it --init --network none --memory 4g --memory-swap 4g --cpus 2 \
  --mount "type=bind,source=${PWD},target=/workspaces/soulkiller" \
  --workdir /workspaces/soulkiller soulkiller-dev bash
~~~

Inside the offline container, prepare the dedicated synthetic evidence. Choose a
new run ID if this one already exists, and use that ID in the following commands.

~~~sh
export PYTHONPATH="$PWD/experiments/text-pdf/src"
python -m soulkiller_text run \
  --corpus experiments/text-pdf/examples/persona-inez --run-id inez-local-001
~~~

## 2. Ask Inez several questions in one session

With the pinned offline 4B model prepared as described in this guide, save
Corin's statement under a fresh turn ID and start the session as Mara:

~~~sh
python -m soulkiller_text memory say --profile inez --turn-id demo-move-001 \
  --speaker Corin --text "I moved to Lyon."
python -m soulkiller_text chat --run-id inez-local-001 --profile inez \
  --speaker Mara --language en --local-model-4b
~~~

Type one question per line:

| Question | What to check |
| --- | --- |
| What do you collect? | The citation resolves to the saved document saying Inez collects paper stars. |
| Where did Corin move? | The answer attributes the statement to Corin; the citation resolves to his saved turn. |
| And which city was that? | Asked right after the move question, Inez again attributes the move to Corin and cites the saved turn. |
| What is your date of birth? | Inez says she does not know and reports `Backend: not_called`. |

Use `/quit` or end of input to exit. Restart and ask “And which city was
that?” as the first question. Inez asks whose move you mean and reports
`Backend: not_called`. Chat keeps one supported moving topic in the current
session and retrieves sources again on every resolved question. The French
equivalent is “Où Corin a-t-il déménagé ?” followed by “Et c’était dans quelle
ville ?”.
Questions and answers leave saved memories unchanged. Use the memory and
style commands to inspect and manage local state.

### Tell Inez something without leaving chat

Start `chat` with `--speaker Corin` and enter this line at the prompt with a
fresh turn ID:

~~~text
/say demo-chat-move-001 I moved to Lyon.
~~~

The receipt shows `"active": true`. Ask `Where did Corin move?` in that session,
then start a session as Mara and ask again. Both answers can cite Corin's saved
turn. Use `memory show` and `memory forget` with the same turn ID to inspect
and remove the memory. Replaying the same `/say` line as Corin after removal
shows `"active": false`. If another active Corin memory matches the question,
inspect the next answer for its citation to that other turn.

### Verify citation display with a scripted answer

~~~sh
python -m soulkiller_text ask --run-id inez-local-001 --profile inez \
  --question "Quelle lampe gardes-tu ?" --evidence-query "lampe bleue" \
  --language fr --demo-case lamp
~~~

Expect the fixed answer `Je garde une lampe bleue. [S1]` and the exact excerpt
from PDF page 1. This mode exercises source selection, citation validation and
display using a scripted response. It can also read the already saved run from
the connected devcontainer.

For English, ask `What do you collect?` with `paper stars` as the evidence
expression, `--language en` and `--demo-case paper-stars`. To see both lamp
colours and citations, ask `De quelle couleur est ta lampe ?` with `lampe`,
`--language fr` and `--demo-case conflict`. The evidence expression is literal
and case-sensitive.

### Ask without an evidence expression

Use the same saved run and omit `--evidence-query` to let the local dialogue
command select passages from the question.

~~~sh
python -m soulkiller_text ask --run-id inez-local-001 --profile inez \
  --question "De quelle couleur est ta lampe ?" --language fr --demo-case conflict
~~~

Expect citations to the two lamp descriptions. The demo supplies fixed answer
text while exercising the same selection and citation checks as a local model.
An out-of-corpus question such as `What is your date of birth?` with
`--language en --demo-case uncertain` returns uncertainty and reports
`Backend: not_called`. Automatic selection uses a small bilingual vocabulary
and literal terms from the question. Use an explicit `--evidence-query` when you
want exact search control. The placement modes require it.

### Recall and forget a statement

Use a fresh synthetic turn ID and the saved evidence run from step 1.
Each command starts a new process. Corin submits the statement, then Mara
asks about it from the same Inez persona.

~~~sh
python -m soulkiller_text memory say --profile inez --turn-id demo-move-001 \
  --speaker Corin --text "I moved to Lyon."
python -m soulkiller_text ask --run-id inez-local-001 --profile inez --speaker Mara \
  --question "Where did Corin move?" --language en --demo-case corin-move
~~~

Expect `Corin said: “I moved to Lyon.” [S1]` in the response text.
When retrieved evidence includes a memory, the application builds the answer
from the cited saved evidence. It quotes each cited statement with its speaker
and presents cited document excerpts separately. A reported disagreement stays
open. Resolve the conversation citation with `memory show`, then forget the memory.

~~~sh
python -m soulkiller_text memory show --profile inez --turn-id demo-move-001
python -m soulkiller_text memory forget --profile inez --turn-id demo-move-001
~~~

Repeating the exact `memory say` command returns `"active": false`.
Repeating the question reports `Backend: not_called`. The original turn
remains visible via `memory show`. Speaker labels are attribution in this
local experiment. The saved statements and suppression markers live inside
the ignored workspace directory. Use synthetic text for these experiments.
The [offline attribution check](../openspec/changes/plan-memory-attribution/design.md#verification)
records the attributed answer from a real Qwen3-4B run.

### Try an explicit speaking-style change

With the offline 4B model prepared, ask the same supported question before
activation, after activation, and after removal:

~~~sh
python -m soulkiller_text ask --run-id inez-local-001 --profile inez --speaker Corin \
  --question "What do you collect?" --language en --local-model-4b
~~~

As Mara, enable the predefined concise setting and inspect its origin:

~~~sh
python -m soulkiller_text style enable --profile inez --turn-id demo-style-001 \
  --speaker Mara --text "Please keep your replies concise."
python -m soulkiller_text style show --profile inez --turn-id demo-style-001
~~~

The receipt shows `"active": true` and Mara's original request. The next local
answer based on documents receives the fixed phrasing instruction. Model
wording can vary, and a short baseline may already be concise.

~~~sh
python -m soulkiller_text style forget --profile inez --turn-id demo-style-001
~~~

Inspect the turn again or repeat the exact enable command to confirm it stays
inactive. Use a fresh turn ID to enable the setting again.

## 3. Try the placement simulation

In the same offline devcontainer, send the approved conflict case to a
separate simulated worker. Use the run ID you prepared in step 1.

~~~sh
python -m soulkiller_text ask --run-id inez-local-001 --profile inez \
  --question "De quelle couleur est ta lampe ?" --evidence-query lampe \
  --language fr --simulate-remote
~~~

Expect `Backend: simulated_placement_worker`, one unresolved disagreement
about the lamp, and two citations resolving to local PDF pages 1 and 2.
The worker returns a fixed answer. This walkthrough uses pipes and runs with
Docker networking disabled. It requires only the existing Python devcontainer.
Check that a no-match case returns uncertainty with `Backend: not_called`.

~~~sh
python -m soulkiller_text ask --run-id inez-local-001 --profile inez \
  --question "What do you know about the comet?" --evidence-query unmatched-comet \
  --language en --simulate-remote
~~~

The simulation accepts the exact questions and evidence expressions in the
[trial case list](../experiments/text-pdf/src/soulkiller_text/placement_cases.py).
It checks the exact prompt bytes against the reviewed synthetic prompts before
launching the worker. The response has a 64 KiB cap and the local child has a
five-second deadline. For an approved endpoint, the
[SSH trial setup](../openspec/changes/plan-inference-placement-trial/design.md#ssh-client-configuration)
documents the remote command and its local evidence requirements.
The separate [real worker smoke test](../openspec/changes/plan-inference-placement-trial/design.md#local-worker-smoke-test)
records an actual Qwen3-4B generation over local pipes. The
[real SSH smoke test](../openspec/changes/plan-inference-placement-trial/design.md#real-ssh-smoke-test-on-one-machine)
records citation resolution and process cleanup across two containers on one host.

## 4. Compare citation formats with Qwen3-1.7B

If the model is absent, run the provisioner from a **connected** Soulkiller
devcontainer terminal. Both containers share the same Soulkiller folder.

~~~sh
bash tools/models/provision-qwen3.sh
~~~

Allow about 1.71 GiB for the model. The tested Linux x86-64 build uses the
upstream AVX2 and FMA defaults. The provisioner verifies the exact size and
SHA-256 before making it available under the ignored `.soulkiller-local/models/`
directory. A repeat verifies the existing file. An invalid existing file stops
the command so you can inspect it. Model weights are kept outside the image.

Back in the offline terminal, compare the baseline and structured format:

~~~sh
for mode in --local-model --local-model-structured; do
  python -m soulkiller_text ask --run-id inez-local-001 --profile inez \
    --question "Quelle lampe gardes-tu ?" --evidence-query "lampe bleue" \
    --language fr "$mode"
done
~~~

For the baseline, the recorded French and English runs returned
`invalid_model_citations` with `inline_id_mismatch`. Their prose omitted markers
for the IDs in the list. In the structured format Soulkiller renders the
markers from the validated IDs. The recorded French answer was
`Je garde une lampe bleue. [S1]`, followed by the exact excerpt on PDF page 1.

Use the English and conflict questions from step 2 with the same two model
flags. Check both colours and whether the answer describes a disagreement
about one lamp. In the comparison both formats resolved the citations but
described two lamps. See the [paired trial results](research/structured-dialogue-trial.md)
for the full matrix.

No eligible match produces explicit uncertainty without starting the server.
All modes reject incomplete saved runs and expressions with more than three
matches. Add `--json` for machine-readable results. Evidence counts and local
timings go to stderr.

## 5. Compare the two models on the conflict

Provision the 4B artifact from a connected Soulkiller devcontainer terminal:

~~~sh
bash tools/models/provision-qwen3.sh qwen3-4b
~~~

The candidate needs an additional 2.33 GiB of storage. The provisioner verifies
the pinned bytes and keeps the 1.7B file available for the comparison. Back in
the offline terminal from step 1, run:

~~~sh
for mode in --local-model-structured --local-model-4b; do
  python -m soulkiller_text ask --run-id inez-local-001 --profile inez \
    --question "De quelle couleur est ta lampe ?" --evidence-query "lampe" \
    --language fr "$mode"
done
~~~

Check whether each answer explains that the sources disagree on the colour of
one lamp and shows both passages. A reply that describes two lamps fails this
case even if its citations resolve. The 4B candidate uses the same structured
citation contract and resource limits. The
[model comparison report](research/local-model-comparison.md) records the
observations. Run `exit` when finished to close the offline container.

The [OpenSpec change](../openspec/changes/plan-local-model-comparison/proposal.md)
defines the scope of the model comparison.
