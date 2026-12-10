# Eighty simulated phones on Niobium Fog

Each phone independently encrypted its observations and permissions under the public key for that run. The evaluator received 240 ciphertexts. A trustee on the Mac decrypted one matching-pair count per job. Every count below agrees with both the direct plaintext enumeration and the packed reference calculation.

| Experiment | Pairs | End to end | Fog job |
|---|---:|---:|---|
| Aligned | 800 | 206.38 s | `99cee755-4774-44ad-8784-9a094b9263fd` |
| Timing shifted | 0 | 177.80 s | `3452ed3d-2028-4f21-93de-84585a149678` |
| Permission withheld | 0 | 148.45 s | `4cea3148-9111-483d-b92d-bfeb8ea21264` |
| Alternate beacons | 800 | 160.32 s | `c9de0c0e-e1f6-4f6a-a0aa-ac51df23e001` |

The aligned run used 1,006,971,120 bytes of serialized witness ciphertexts, excluding evaluation keys. The encrypted result occupied 1,049,731 bytes. The public answer is one integer.

The larger fixture repeats the same four visit patterns with 20 phones per group. Two matching groups contribute 20 × 20 pairs each. The score counts ordered pairs in a shared time and beacon cell. A zero means there was insufficient permitted evidence. It cannot identify the reason on its own.

This tests more contributors at a fixed number of locations and time slots. The signed eight-phone replay remains separate. Neither experiment establishes human presence or resistance to inference across repeated queries.

Elapsed time includes fresh key generation, sequential witness encryption, transfers, queueing, evaluation and decryption. The client sampled Fog metadata once. Some snapshots may still say running even though the client received and decrypted the result. Missing remote timings are unknown. The client checked all 32,768 complex slots against the rounded count with a tolerance of 0.01.

[VM comparison](scale80-vm.md) · [Recorded measurements](scale80.json) · [Reproduce the benchmark](../indirect/scale80.md) · [Eight-phone results](indirect-results.md)
