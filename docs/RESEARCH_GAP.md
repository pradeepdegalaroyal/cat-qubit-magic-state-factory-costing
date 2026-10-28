# Research gap

## State of the art in the provided literature

The brief contains no paper on magic state distillation itself, so the distillation protocol used here (the 15-to-1 protocol) is taken as common background and is not cited. What the brief does contain is the experimental and theoretical context in which a factory would have to run.

- Logical-qubit experiments report one logical error number per memory: a surface code scaled to larger distance (Acharya et al., 2023, doi:10.1038/s41586-022-05434-1), a distance-7 surface code below threshold with a real-time decoder (Zobrist et al., 2025, doi:10.1038/s41586-024-08449-y), real-time quantum error correction (QEC) beyond break-even on a bosonic code (Sivak et al., 2023, doi:10.1038/s41586-023-05782-6), and a programmable processor on up to 280 physical atoms (Bluvstein et al., 2024, doi:10.1038/s41586-023-06927-3).
- Low-density parity-check (LDPC) memories promise lower overhead (Bravyi et al., 2024, doi:10.1038/s41586-024-07107-7).
- Reviews say the same thing from the algorithm side: variational quantum algorithms (VQAs) "require systematic reassessment" as hardware moves to fault-tolerant (FT) regimes (Wang et al., 2027, doi:10.15302/frontphys.2027.023301), and the Quantum Approximate Optimization Algorithm (QAOA) review lists noise resilience as open (Blekos et al., 2024, doi:10.1016/j.physrep.2024.03.002).
- Recent compilation-style work treats placement as exact combinatorial optimisation (Valois et al., 2027, doi:10.1007/978-3-032-35248-4_37) and shows that only the checks touching erased qudits need be measured (Matsumoto, 2027, doi:10.1007/s40314-026-03881-4).

## Related work table

The brief labels every paper "other", so the role column is my own classification from date and citation count.

| Paper | Year | Role | What it does | What it does NOT cover |
|---|---|---|---|---|
| Acharya et al., doi:10.1038/s41586-022-05434-1 | 2023 | landmark | Surface-code logical qubit, error versus distance | Cost of non-Clifford resource states |
| Zobrist et al., doi:10.1038/s41586-024-08449-y | 2025 | landmark | Below-threshold distance-5 and 7 memories | Biased noise; factory space-time volume |
| Sivak et al., doi:10.1038/s41586-023-05782-6 | 2023 | landmark | Real-time QEC beyond break-even, bosonic code | Multi-level distillation on such a code |
| Bluvstein et al., doi:10.1038/s41586-023-06927-3 | 2024 | landmark | Logical processor, logical-level control | Resource-state factory costing |
| Bravyi et al., doi:10.1038/s41586-024-07107-7 | 2024 | landmark | High-threshold LDPC memory | Factory layouts on LDPC codes |
| Kim et al., doi:10.1038/s41586-023-06096-3 | 2023 | landmark | Utility with error mitigation before FT | Anything past the noisy regime |
| Blekos et al., doi:10.1016/j.physrep.2024.03.002 | 2024 | review | QAOA variants, noise resilience | FT-era resources |
| Wang et al., doi:10.15302/frontphys.2027.023301 | 2027 | review | VQAs toward FT; calls for reassessment | Quantitative resource model |
| Azuma et al., doi:10.1103/RevModPhys.95.045006 | 2023 | review | Quantum repeaters, open challenges | Computation resources |
| Valois et al., doi:10.1007/978-3-032-35248-4_37 | 2027 | recent | Exact parallel branch-and-bound qubit mapping | FT layouts; cost model |
| Matsumoto, doi:10.1007/s40314-026-03881-4 | 2027 | recent | Measure only relevant stabilizers for erasures | Distillation checks |
| Wołk et al., doi:10.1016/j.ins.2026.124187 | 2027 | recent | Constrained QAOA mixer, circuit-size versus noise trade | Fault-tolerant resources |
| Bartolucci et al., doi:10.1038/s41467-023-36493-1 | 2023 | adjacent | Fusion-based FT model for photonics | Cat-qubit repetition codes |
| Das and Dash, doi:10.1007/978-3-032-35516-4_32 | 2027 | adjacent | Quantum Hamming encoder and decoder | Distillation use of Hamming structure |

## The gap

Every memory paper above reports a single logical error rate, and the reviews ask for FT-era resource accounting, but none turns a *biased* logical error model into the cost of the non-Clifford resource (the T state) that a FT computer consumes. In a repetition code on cat qubits the phase-flip error falls with code distance, while the bit-flip error does not: it grows with the number of qubits and cycles a patch lives for, and the 15-to-1 filter does not catch it. A resource estimator that tracks only phase flips therefore picks the wrong design, and the mean photon number of the cat (a hardware dial) becomes a design variable alongside code distances.

**Novelty in one sentence:** a validated, exhaustive design-space search that co-optimises cat size, number of distillation levels and per-level code distance for a repetition-code 15-to-1 factory, with an explicit bit-flip floor and an unfolded (physical-level) first stage.

## Hypotheses and success metrics (simulation only; thresholds set after exploratory runs of the model and before the production run)

- **H1.** A Z-only (bias-blind) recipe selects designs whose true output error exceeds the target. Metric: true error divided by target, and the fraction of grid cells where it exceeds 1.
- **H2.** Co-optimising cat size lowers volume by at least 20 percent against the best fixed cat size at one or more targets at the default operating point, and reaches targets no fixed size reaches. Metric: space-time volume per output state (qubit-cycles).
- **H3.** The physical-level first stage never lowers the optimum volume at the default operating point. Metric: volume with and without it. H3 is falsified if any cell gains.

Scale: everything is a parametric model evaluated exactly or by sampling on a laptop; no device data are used and no hardware claim is made.
