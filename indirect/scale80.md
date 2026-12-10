# Eighty simulated phones

Run `bash indirect/scale80.sh` on the Mac with Docker, the existing SDK image and a local Fog login. Supply scenario names to run a subset. For example, `bash indirect/scale80.sh aligned` builds and submits one job. Reports land in `runs/indirect-80/`. Existing eight-phone reports, signed receipts and replay files stay separate. The web verifier currently supports the original eight-phone scope only.

Each job creates a fresh shared public key, 80 independent encryption processes and 240 input ciphertexts. Four groups of 20 phones repeat the original visit patterns. The eight CKKS lanes in one period represent two roles across four cells. They do not limit the number of contributors. Packing and multiplication depth are unchanged.

The general search space is 80 × 79 ordered distinct submissions × two intermediate beacons × two time slots, or 25,280 possible matches. The circuit aggregates earlier submissions with a running sum. It does not perform 25,280 separate pairwise evaluations. This tests contributor volume with the same small topology. It does not measure production throughput or independent human attendance.

| Synthetic case | Plaintext expectation |
| --- | ---: |
| Aligned | 800 |
| Shifted timing | 0 |
| Permission withheld on one side | 0 |
| Alternate intermediate beacons | 800 |

The positive count is two groups of 20 × 20 matching pairs. Every Fog result must match the independent enumerator after rounding and satisfy the original real and imaginary error tolerances across all 32,768 slots. Check the job ID, target, diagnostics and end-to-end timing in each measured report before citing a result. The plaintext values above are predictions only.

## Optional VM comparison

From the Mac, run these commands in order with the existing SSH alias and prebuilt SDK.

```sh
bash indirect/vm.sh setup
bash indirect/vm.sh login
bash indirect/vm.sh run aligned
```

Setup transfers source into ~/ec-hackathon-80, builds the native drivers and runs a local encrypted CPU check. Login uses the VM's own Fog credentials. The final command submits one new job and fetches VM Fog reports into runs/indirect-80. Repeat the final command with another scenario if needed. Use `bash indirect/vm.sh fetch` to retry just the download.

The VM holds the disposable trustee key during the run. All roles share one trusted VM account. No Mac credential file goes to the VM. Compare end-to-end and upload timings separately. The Mac uses Docker whereas the VM runs native processes.
