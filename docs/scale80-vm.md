# Two clients, the same 80-phone experiments

The aligned run returned **800 matching pairs in 42.5 seconds end to end** from the hackathon VM. Shifting the timing returned zero in 44.9 seconds. Both clients submitted to Niobium Fog. Each decrypted result agreed with independent plaintext enumeration and passed the numerical checks across all 32,768 slots.

| Seconds | Aligned, Mac | Aligned, VM | Shifted, Mac | Shifted, VM |
|---|---:|---:|---:|---:|
| End to end | 206.384 | 42.485 | 177.799 | 44.905 |
| Independent encryption | 24.073 | 16.963 | 20.822 | 17.070 |
| Evaluation including transfers | 180.802 | 24.617 | 155.384 | 26.905 |
| Upload within evaluation | Unknown | Unknown | 135.996 | Unknown |
| Decryption | 0.274 | 0.080 | 0.234 | 0.080 |

The Mac took 4.86 times as long on the aligned case and 3.96 times as long on the shifted case. Most of the elapsed time difference occurred during evaluation and transfers. The client sampled job metadata before all transfer timings were available. Accelerator-only time is unknown.

Both clients used the same circuit, parameters and input volume. Each run generated fresh keys. Client hardware, network path, process isolation and job conditions differed. These are individual measurements.

On the Mac, separate containers restricted each role's file access. On the VM, native processes shared one trusted account that could inspect all roles, including the trustee. In both setups the evaluator received ciphertexts and evaluation material.

| Client | Case | Fog job |
|---|---|---|
| [Mac](scale80.json) | Aligned | `99cee755-4774-44ad-8784-9a094b9263fd` |
| [VM](scale80-vm.json) | Aligned | `ac05216c-0763-4e80-bafb-2e3d24751a3e` |
| [Mac](scale80.json) | Shifted | `3452ed3d-2028-4f21-93de-84585a149678` |
| [VM](scale80-vm.json) | Shifted | `9e999f06-8b3a-4e55-8cb8-75c0a216616c` |

[All four Mac scenarios](scale80.md) · [Reproduction instructions](../indirect/scale80.md)
