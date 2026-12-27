## What stays on the client

Reuse the Inez synthetic fixture, local evidence selection, prompt builder,
response validation and citation renderer. Compare the structured 4B mode
against an explicit remote trial mode with the same artifact hash, pinned
llama.cpp source/build settings, prompt, citation constraints and generation
settings. Keep retrieval and source resolution local. If evidence is empty
or the fixture is not the approved synthetic run, the remote trial does not
start a connection. Verify the saved fixture against reviewed synthetic
content and the trial question/language/query tuple against the approved
cases before constructing any outbound request.

## Request and worker

Send one versioned, bounded UTF-8 JSON request over SSH standard input. The
payload carries only the generated synthetic prompt and its request-local
citation IDs. Keep generation settings and the artifact pin fixed at both ends.
The prompt includes the approved synthetic question and excerpts, so those
bytes do cross the boundary. File paths, complete documents, source-location
metadata, other questions, histories, memories and secrets stay local.
Return only one bounded JSON result with the model response and bounded
runtime measurements. Treat all worker output as untrusted. Only the client
validates and resolves citation IDs. Never use the reply to choose a file,
execute a command or rewrite the saved run.

Use an explicit endpoint profile and a dedicated key with an independently
verified host key. The profile, key and known-hosts file live in ignored
repository-local storage. Use a pinned OpenSSH client in the devcontainer
(check the existing image first), batch mode, a fixed destination per
invocation and a dedicated known-hosts file with strict checking. Disable
ambient SSH configuration, agent use, forwarding, proxies, interactive
prompts and session reuse. Use a dedicated restricted key and fixed remote
command with no PTY or forwarding. The trial will run over a private route
without exposing an inference API. The worker takes one request and starts
the existing guarded offline runtime in an isolated Linux container. Keep
SSH termination outside the inference container and verify that the container
has no external network. The worker gets access to the pinned runtime/model
and the request stream. It receives no source corpus mount, Docker socket or
host credential mount. The operator must approve any remote setup separately.
[OpenSSH client options](https://man.openbsd.org/ssh_config)
and [server key restrictions](https://man.openbsd.org/sshd.8).

Cap request and response at 64 KiB each, including framing. Reject oversized
or incomplete frames, extra output and unrecognized protocol versions.
Apply a five-second connection timeout and a 180-second end-to-end deadline
per question. The worker has its own shorter deadline (170 seconds from
session start), so a disconnected client cannot leave unbounded work.
Run one request at a time with no automatic retries, fallback or remote
downloads. Timeouts, failed checks and malformed output give a fixed
diagnostic and no answer. The client must terminate and reap its transport
process. The worker must release its runtime process and container on
completion, expiry or failure. Verify cleanup on forced disconnect before
the live comparison.

Keep prompt and completion content in memory during the remote request and
omit it from routine logs, diagnostics and process arguments. Review the
operator's SSH/session logging, crash dumps and storage policy before a
live run. SSH protects transport to the authenticated endpoint. The
operator must trust the endpoint and verify its actual runtime and data
handling. Keep any retained raw synthetic evidence in ignored local
storage and publish only approved reference limits and aggregate results.

## Paired trial and interpretation

Run the same five generation cases and no-match control from the
[offline comparison](../../../docs/research/local-model-comparison.md) in
both modes. Confirm prompt and citation-constraint equality locally.
Use separate clean client containers per arm with a declared 4 GiB cap,
no swap and two CPUs. Run the worker at the same CPU-only limits and record
its runtime pin and limits independently. Keep the local reference arm
offline. Record wall time from client command start to rendered answer,
client and worker cgroup memory peaks (including cache), model startup and
generation time, token counts, limits reached, and each failed or skipped
case. Report the two cgroup peaks separately. Use one pass per arm, with at
most ten generation attempts and a 30-minute overall limit. Stop on a
containment failure, identity mismatch, timeout or reached trial limit.
Report the test order and cache conditions.

A usable trial arm has five resolving and factually supported answers,
an abstention with zero inference on no match, and a maximum of 60 seconds
to answer each generation case. This latency target is proposed for the
manual smoke test. Score content, citations and response status separately,
including the known mismatch between the archived-instruction refusal and
its status label. Report how much client memory moves to the worker and what
happens to user-visible time. Different CPUs, networks and caches can affect
elapsed time even under identical resource ceilings. A faster-worker or
hosted comparison would require its own approved profile. Native Windows
performance and the production default remain open.


## Local worker smoke test

The executable worker runs as `python -m soulkiller_text.placement_runtime_worker`
from the experiment workspace, with `experiments/text-pdf/src` on `PYTHONPATH`.
Send the canonical version-1 request bytes on stdin and close the stream. Use
only the reviewed synthetic frames generated by the client. Successful stdout
contains one canonical JSON object with `version`, `completion` and `metrics`.
Metrics report `startup_ms`, `generation_ms`, `prompt_tokens`,
`completion_tokens` and `memory_peak_bytes`. A failed worker exits nonzero.
The cgroup peak includes cache and other container processes. Use a fresh
container for a per-run measurement.

In one offline devcontainer run with 4 GiB RAM, zero swap and two CPUs, the
already provisioned 4B model took 10.483 s to start and 13.970 s to generate
from 222 prompt tokens, producing 75 output tokens. The cgroup peak was
4,294,971,392 bytes. The answer described a disagreement about one lamp.
The client resolved both citations to local PDF pages 1 and 2, and the
worker's model listener closed. This smoke test exercises the real worker
over local pipes. A paired placement measurement uses the SSH client described below.

## SSH client configuration

After approving the live endpoint, use a connected devcontainer and place three
files in the ignored `.soulkiller-local/placement-ssh/` directory.

- `endpoint.json` contains exactly `host`, `port` and `user`. Use a numeric
  RFC 1918 IPv4 address reachable over the designated private route, a port
  number and the dedicated account name.
- `identity` contains the dedicated OpenSSH private key for the trial account.
  Use an identity compatible with noninteractive public-key authentication.
- `known_hosts` contains one LF-terminated line of the form
  `soulkiller-placement ssh-ed25519 <base64-public-key>` with no comment.
  Verify the server's fingerprint through a separate trusted channel before
  putting its public key here.

Use a server-side restricted key with a forced command. Have that command
accept only the literal `SSH_ORIGINAL_COMMAND` value
`soulkiller-placement-worker-v1` and invoke the reviewed one-shot worker
container with stdin attached, the model mounted read-only and the offline
resource limits above. Send only the worker's response on stdout. Keep the
launcher and key provisioning in the approved operator setup. Verify long
session cleanup and worker-container removal before the paired measurements.
[OpenSSH server key options](https://man.openbsd.org/sshd#AUTHORIZED_KEYS_FILE_FORMAT)

Prepare the saved synthetic run in the offline container as usual. From the
connected client devcontainer, use the same run ID for the pinned conflict case.

~~~sh
export PYTHONPATH="$PWD/experiments/text-pdf/src"
python -m soulkiller_text ask --run-id inez-local-001 --profile inez \
  --question "De quelle couleur est ta lampe ?" --evidence-query lampe \
  --language fr --remote-ssh
~~~

The client prints bounded worker metrics on stderr and resolves validated
citation IDs against the saved evidence. The no-match case makes zero SSH
connections. A failed connection emits a fixed category, including when
authentication or host-key verification fails. Client credentials are copied
to a private container temporary directory for the lifetime of the subprocess.
The existing Python editor settings, pre-commit secret scan and CI gates
cover the added Python. The OpenSSH pin is checked in the devcontainer and
the application tests require no configured endpoint or model.

## Real SSH smoke test on one machine

The maintainer approved a functional trial with two Docker containers on one
physical machine. The client used the merged placement CLI and an existing
saved synthetic Inez run. The server used a temporary OpenSSH listener and a
forced command for the pinned Qwen3-4B Q4_K_M worker. The command started
inference in a loopback-only Linux network namespace and dropped privileges
before loading the model. The server container used two CPUs, a 4 GiB memory
limit and zero swap. The corpus and citation resolution stayed in the client.

- **Completed request.** The French lamp-conflict question returned status
  `conflict`. Qwen described two conflicting accounts of the colour of one
  lamp. The client resolved `[S1]` and `[S2]` to the saved excerpts on pages
  1 and 2 of the local synthetic PDF.
- **Interrupted request.** On a second invocation, the test terminated the
  client SSH process after observing the worker and its `llama-server` child.
  The CLI exited with `placement_ssh_failed` and produced no answer. The first
  cleanup check, 8.7 seconds after the cutoff, found both processes gone.
  Both test containers were stopped after verification.

The 8.7 seconds is an upper bound based on the cleanup observation. It is
independent of the exact exit time or cause. The SSH daemon and the isolated
inference process shared the server container for this test. Cleanup of a
separate worker container in the eventual deployment remains an outstanding
check. The paired performance comparison is deferred until a second physical
machine is available.
