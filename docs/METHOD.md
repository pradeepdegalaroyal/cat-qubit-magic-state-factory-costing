# Method

All numbers are produced by `python experiments/run_all.py`; the model is illustrative and not calibrated to a device.

## Hardware model (assumed)

A cat qubit with mean photon number n suffers, per code cycle, a phase flip with probability p0 = g n + p_floor and a bit flip with probability eps = eps0 exp(-2 n). Defaults: g = 1e-4, p_floor = 1e-4, eps0 = 1.

A logical patch is a phase-flip repetition code on d cat qubits (2d - 1 qubits with check ancillas). Majority-vote decoding with perfect syndromes gives a logical phase-flip probability per cycle of P_maj(d, p0) (exact binomial tail). A single bit flip on any data qubit is a logical bit flip, so the logical bit-flip probability grows with d (qubits) times the cycles in a round.

## One distillation level

A round of the 15-to-1 protocol takes c_t d cycles (c_t = 6) and uses 11 patches.

1. 15 input T states each carry a phase flip with probability p_in plus the patch error q_z accumulated during the round.
2. Four parity checks (syndrome = exclusive-or (XOR) of the 1-based positions of flipped qubits) are measured; each readout flips with probability q_z. A round is accepted when the observed syndrome is zero. The output is wrong when the flip pattern has odd weight. This is enumerated **exactly** over all 2^15 patterns (leading term 35 p^3) and checked by sampling.
3. The output patch is exposed to unfiltered phase flips for half a round (0.5 q_z).
4. Bit flips are not filtered: the output bit-flip probability is 1 - (1 - px_in)^15 (1 - q_x)^11. This is a conservative assumption; Pauli-twirling and bit-flip detection by additional checks would relax it.
5. Volume per attempt = 11 (2d - 1) c_t d qubit-cycles. Cost per accepted output = (volume + 15 x cost of one input) / P_accept.

A design is a cat size n in {4, 6, ..., 32} and 1 to 3 levels with non-decreasing distances in {1, 3, ..., 25}; a first-level distance of 1 is the unfolded (physical-level) stage. Raw T states are injected with error 10 p0. That gives 8355 designs, all evaluated.

## Baselines

- **Standard quantum baseline:** the literature-style 15-to-1 factory with fixed operating cat size (8, 12, 16 or 20) and bias-aware scoring, single or multi-level.
- **Classical baselines:** (a) the bias-blind recipe, which optimises with phase flips only and fixed cat size (4 is what a phase-flip-only optimiser picks, 8 and 12 are typical choices), then is scored with the true model; (b) random search with 300 evaluations, 5 seeds.
- **Proposed:** exhaustive search over cat size, levels and distances.

## Metrics

Total output error (phase and bit flip combined), space-time volume per output state (qubit-cycles), footprint (largest level, qubits), feasibility against a target in {1e-4, 1e-6, 1e-9, 1e-12, 1e-15}.

## Ablation, sweeps, seeds

- **Ablation:** drop the physical-level stage; drop multi-level (single level, up to two levels); fix cat size; drop the bit-flip floor (bias-blind).
- **Noise and robustness sweep:** phase map over g in [1e-5, 4e-4] and target error in [1e-15, 1e-4] on a 14 x 14 grid; bit-flip prefactor eps0 swept over eight decades.
- **Seeds:** 5 Monte Carlo seeds for the sampling validation; 5 assumption seeds that perturb g, p_floor, eps0, c_t, patch count and injection error by log-normal factors with sigma = 0.25. Mean and standard deviation are reported over seeds.
