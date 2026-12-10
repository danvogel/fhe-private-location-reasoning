# Earlier experiment · conference attendance

Run the commands in this guide from the repository root.


This separate 16-phone prototype releases six aggregate counts. Its instructions and privacy model below apply to that experiment.

[Original silent video](mango.mp4) · [Recorded Fog job](../web/fog.json) · [Privacy model](threat-model.md)

A year from now, I interview someone who says they attended this Seattle hackathon. So did I. We never met. What could they show me without asking the organizers for an attendee list?

Imagine a cheap NFC sticker on a meeting table. A candidate keeps a receipt from that sticker. Other attendees privately corroborate its association with registration. By the interview, the sticker is gone. The candidate can still choose to share that one receipt, and the interviewer can assess the historical evidence behind it.

**An event organizer could give attendees a lasting way to substantiate participation without maintaining a readable movement history.** An enterprise could use the same evidence to decide which physical checkpoints deserve inspection. Registration, venue records and vendor attestations could provide other references with permission. This experiment uses no real attendee or partner records.

## Try the interview

Run `python3 -m http.server 8765 --bind 127.0.0.1 --directory web` from the repository. If the projector is already running, use the same links directly.

1. [Play the conference](http://127.0.0.1:8765/conference.html). Treat the cube as registration, the book as mobile and the sticker as a temporary meeting point. Move the book, then retire the sticker.
2. Jump one year. As the candidate, choose the sticker receipt and download it. The candidate is separate from the 16 contributing phones.
3. Open the [interviewer](http://127.0.0.1:8765/verify.html). Drop the file into the chooser. This page only needs the presented receipt, the bundled example public key and the historical report. It never loads the wallet or uploads the receipt.
4. Compare the book. Both receipts have valid signatures, yet the observations give them very different context. Change the date inside either file and verification fails.

**What actually runs.** Niobium Fog evaluates encrypted encounters and encrypted permissions. The browser subsequently verifies an ECDSA signature on a synthetic receipt and looks up one released edge locally. No new Fog job or phone contact is needed at interview time. The aggregate graph is visible in this demo. The receipts are public, copyable examples signed with a fictional key. The verifier trusts the report separately. There is no identity binding, live NFC, independent time authority or proof of human attendance.

## The result on Fog

| Permitted co-observations | Morning | Afternoon |
|---|---:|---:|
| Cube and book | 112 | 16 |
| Book and sticker | 112 | 16 |
| Cube and sticker | 112 | 128 |

Each tag appeared in exactly 256 windows in each period. The individual totals conceal a change. **Inspect the book.** Its association with both other objects weakened while theirs held up. A change in visitor behavior could also explain this pattern. The evidence helps an operator decide where to investigate.

In the [recorded Fog job](../web/fog.json), 16 simulated phones contributed 1,024 windows. All six decrypted counts matched the plaintext twin after rounding. Maximum absolute error was 0.00000223 counts. The run took **34.28 seconds end to end**, including fresh keys, containers, transfers and decryption.

**Replay without Fog credentials** by running `python3 -m http.server 8765 --bind 127.0.0.1 --directory web` and opening [Recorded Fog](http://127.0.0.1:8765/). Switch from morning to afternoon. Manually retiring the sticker illustrates why old evidence remains useful after a seal breaks.

## Many data owners, one encryption key

Each simulated phone encrypts independently under a common public key. Phones share a slot layout and never exchange histories. Fog multiplies the two encounter bits by the permission bit before summing across windows and phones. The evaluator sees ciphertexts, workload shape and metadata. The operator receives the six aggregate counts.

One local trustee holds the secret key. The demo assumes honest execution and separation of inputs from the trustee, which could decrypt any input it obtained. Encrypted permission bits alone cannot stop a malicious evaluator from changing the computation. See the [threat model](threat-model.md).

For this fixed report, phones could precompute contributions for secure aggregation. FHE lets the evaluator apply rules to the underlying encrypted observations while the phones are offline. Future work includes authorizing new analyses and limiting what successive releases reveal.

## Reproduce the computation

_Built with the [Niobium FHE Application Design AI Assistant (FHEanna)](https://www.skills.sh/niobiuminc/niobium-skills/fhe-application-design)._

Each simulated phone independently encrypts its encounters **and** its permission
to count each pair. Fog multiplies and reduces the encrypted inputs. A local
trustee decrypts one aggregate payload and releases six verified counts.
All encounters, phones, policies, windows and retirement events are simulations.

Use the existing `ghcr.io/niobiuminc/fhe-dev:latest` image. No dependency install or
SDK rebuild is needed. Fog credentials stay in `~/.fog` (override `FOG_HOME`).
They are mounted read-only only for Fog submission. No keys enter the browser.

```sh
# Build the four small drivers and compile the .niob arithmetic
bash build.sh

# Fast reference, packing and privacy-semantics checks
python3 reference.py
python3 -m unittest discover -s tests -v
node --test tests/interview.test.mjs  # optional receipt checks, Node 22+

# New real Fog report, 2 phones (default); then the complete 16-phone fixture
bash run_test.sh
bash run_test.sh --witnesses 16

# Projector / replay; binds only to loopback
python3 serve.py
# Open http://127.0.0.1:8765
```

The projector offers **Recorded Fog**, **Live Fog** and **Local test**. Recorded
Fog loads a sanitized successful remote run. Live Fog starts a new two-phone job
and displays results only after remote completion and validation. Local test is
explicitly labeled and requires a saved CPU result. A static server can replay the
saved files, but Live Fog requires `serve.py`. The two period views come from one
job. Retire sticker simulates a cutoff after afternoon and preserves history;
Reset resets the presentation only. There are no evening measurements.

For correctness checks without cloud submission:

```sh
bash run_test.sh --cpu
bash run_test.sh --sim-full   # real-math recording; bit-identical ring replay check
bash run_test.sh --sim        # hollow recording; reconstruct using local simulator
bash run_test.sh --cpu --witnesses 16
bash run_test.sh --cpu --fixture denied
# Other private fixtures: zero, split-phone, adjacent, boundary, ab-only, no-ab, all
python3 tests/encrypted_acceptance.py  # private encrypted acceptance suite
```

`--sim` and `--sim-full` are local tests, never Fog results. No automatic fallback.
Every invocation makes fresh keys and fresh ciphertext randomness. Runtime homes
live in a private temporary directory and are removed on exit. One witness
container at a time receives only public context/key and its own output mount.
The evaluator container receives ciphertexts and evaluation material only; the
trustee decryptor receives only its private home and final encrypted report.
The same DSL-generated circuit runs in CPU, local replay and Fog modes.

Successful runs save sanitized JSON under `runs/`: six unrounded and rounded
counts, reference comparisons, job ID, parameters, byte counts, timings and an
actual ciphertext excerpt. Only standard fixtures populate the projector; private
permission tests do not. Bulk artifacts and secrets are ignored and temporary.
Available Fog job metadata supplies queue and upload/download timings; remote
compute time remains null because it is not reported separately. Evaluator
wall time includes Fog provisioning, recording, transfers and remote execution.
Application serialization sizes are not claimed to be transport byte counts.
Peak RSS describes the local evaluator wrapper, not remote hardware memory.

The independent reference expects:

| Phones | Morning AB / AC / BC | Afternoon AB / AC / BC |
|---|---|---|
| 2 | 28 / 14 / 14 | 4 / 16 / 2 |
| 16 | 112 / 112 / 112 | 16 / 128 / 16 |

No display count is hardcoded. The 16-phone fixture has 1,024 windows total,
512 per period. Every object appears in 256 windows per period, and eight phones
permit each pair. These marginals describe the public fixture only.

Read [design](demo-design.md), [threat model](threat-model.md),
[results](results.md) and the [three-minute demo](demo-script.md).
This demonstrates confidentiality against an honest-but-curious compute service.
It does not establish human presence, exact location, movement, tamper detection,
malicious-evaluator integrity, threshold release or production privacy governance.

```sh
make clean  # remove generated build files; preserve sanitized recorded results
```
