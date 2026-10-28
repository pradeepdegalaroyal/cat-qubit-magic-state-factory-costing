# Cat-qubit magic state factory costing: the bit-flip floor decides the design

[![License: MIT](https://img.shields.io/badge/license-MIT-black.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](pyproject.toml)
[![continuous integration](https://github.com/pradeepdegalaroyal/cat-qubit-magic-state-factory-costing/actions/workflows/ci.yml/badge.svg)](https://github.com/pradeepdegalaroyal/cat-qubit-magic-state-factory-costing/actions/workflows/ci.yml)

## Results at a glance

Simulation study with a parametric, uncalibrated device model (defaults: phase-flip probability per cycle 1e-4 per photon plus 1e-4, bit-flip probability exp(-2 n) per cycle for mean photon number n). Cost is space-time volume per accepted T state (the magic state of the T gate), in qubit-cycles; the footprint is the qubit count of the largest level. All numbers come from `results/main_comparison.csv`.

| Target output error | Co-optimised design: cat size n, code distances, volume (footprint) | Best fixed cat size, bias-aware | Bias-blind, n = 8: true error / target | Bias-blind, n = 12: true error / target |
|---|---|---|---|---|
| 1e-4 | n = 10, d = 3, 1.17e3 (55) | n = 12: 2.57e3 (2.2x more) | 1.20 (misses) | 0.52 (meets) |
| 1e-6 | n = 12, d = 3-5, 2.11e4 (99) | n = 12: 2.11e4 (same) | 1.24e3 (misses) | 0.74 (meets) |
| 1e-9 | n = 16, d = 3-9, 2.95e4 (187) | n = 16: 2.95e4 (same) | 1.42e5 (misses) | 5.55e2 (misses) |
| 1e-12 | n = 20, d = 3-5-13, 3.76e5 (275) | only n = 20 reaches it | 4.32e5 (misses) | 2.05e5 (misses) |
| 1e-15 | n = 20, d = 3-5-15, 3.83e5 (319) | only n = 20 reaches it | 6.45e5 (misses) | 6.66e5 (misses) |

![Phase map of where co-optimising the cat size pays off](figures/fig3_phase.png)

*Figure 1. Filled contour over phase-flip rate and target error: choosing the cat size per target saves up to 4.6x volume against the best of four fixed sizes, but the median saving over the 184 comparable cells is 1.0x.*

## What is new here

- The 15-to-1 filter on phase flips is enumerated exactly (all 2^15 patterns, including noisy readout) and validated by sampling; the bit-flip floor of a repetition code is added as an explicit, unfiltered error source.
- The mean photon number of the cat is treated as a design variable together with the number of distillation levels and the per-level code distance, searched exhaustively over 8355 designs.
- The unfolded (physical-level) first stage is a member of the same search, so the two-stage question (physical level then logical level) is answered by the optimiser rather than assumed.
- A bias-blind recipe is scored against the true model, which makes the cost of ignoring the bit-flip floor a measured number.

## Abstract

Magic state factories dominate the space-time cost of fault-tolerant computation, and on a cat-qubit repetition code their cost is set by two different errors: phase flips, which the code and the 15-to-1 filter suppress, and bit flips, which neither suppresses. I build a parametric model with an exactly enumerated 15-to-1 filter and search 8355 factory designs over cat size, one to three levels and code distances. A design chosen with phase flips only misses its target at every tested target for cat size 8 and at all targets of 1e-9 or below for cat size 12, while a bias-aware search reaches 1e-15 at 3.83e5 qubit-cycles per output state (simulation, assumed parameters).

## Method

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#ffffff', 'primaryTextColor': '#000000', 'primaryBorderColor': '#000000', 'lineColor': '#000000', 'secondaryColor': '#ffffff', 'tertiaryColor': '#ffffff', 'background': '#ffffff', 'noteBkgColor': '#ffffff', 'noteTextColor': '#000000', 'actorBkg': '#ffffff', 'actorBorder': '#000000', 'actorTextColor': '#000000', 'signalColor': '#000000', 'signalTextColor': '#000000', 'labelBoxBkgColor': '#ffffff', 'labelTextColor': '#000000', 'clusterBkg': '#ffffff', 'clusterBorder': '#000000'}}}%%
flowchart TD
    A["Inputs: target output error and<br/>assumed device parameters"]
    B["search.py: enumerate 8355 designs<br/>cat size n, 1 to 3 levels, distances"]
    C["distill15.py: exact 15-to-1 filter<br/>and acceptance probability per level"]
    D{"Does the designer model<br/>include the bit-flip floor?"}
    E["factory.py: bias-aware score with<br/>phase-flip and bit-flip errors"]
    F["Bias-blind: score with phase flips<br/>only, then re-score with the true model"]
    G{"Is the total output error<br/>at or below the target?"}
    H["No: reject the design"]
    I["Yes: keep the design and compute<br/>volume in qubit-cycles per output"]
    J{"Is it the cheapest kept design?"}
    K["Yes: store as best design"]
    L["No: keep the previous best"]
    M["search.py: report cat size, distances,<br/>volume and footprint"]
    A --> B --> C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    G --> I
    I --> J
    J --> K
    J --> L
    K --> M
    L --> M
    classDef bw fill:#ffffff,stroke:#000000,color:#000000,stroke-width:2px;
    class A,B,C,D,E,F,G,H,I,J,K,L,M bw;
```

Diamonds are decisions; boxes starting with "Yes" or "No" are the two outgoing branches of the diamond above them.

Per level, 15 input T states pass four parity checks whose readout can flip; a round is accepted when the observed syndrome is zero. Phase flips from the inputs and from the repetition-code patches (exact binomial majority vote) enter the exact enumeration, bit flips pass straight through (a conservative assumption). Cost per accepted output includes the discarded inputs of all lower levels. Full details are in [docs/METHOD.md](docs/METHOD.md); the research question is in [docs/RESEARCH_GAP.md](docs/RESEARCH_GAP.md).

## Motivation

Logical-qubit experiments now show error suppression with code size on superconducting, atom-array and bosonic platforms (Acharya et al., 2023, doi:10.1038/s41586-022-05434-1; Zobrist et al., 2025, doi:10.1038/s41586-024-08449-y; Sivak et al., 2023, doi:10.1038/s41586-023-05782-6; Bluvstein et al., 2024, doi:10.1038/s41586-023-06927-3), and low-density parity-check (LDPC) memories promise lower overhead (Bravyi et al., 2024, doi:10.1038/s41586-024-07107-7). Reviews of variational algorithms ask for a reassessment as hardware moves to fault-tolerant regimes (Wang et al., 2027, doi:10.15302/frontphys.2027.023301). What is missing in those papers is the translation from a biased logical error model into the cost of the non-Clifford resource that a fault-tolerant machine consumes.

## Research gap

Memory papers report one logical error rate per patch. In a phase-flip repetition code on cat qubits the logical phase flip falls with distance, but the logical bit flip grows with the number of qubits and cycles a patch lives for, and the 15-to-1 parity checks do not detect it. Design recipes that track only phase flips can therefore pick the wrong code distance and, more importantly, the wrong cat size. Hypotheses tested here (see [docs/RESEARCH_GAP.md](docs/RESEARCH_GAP.md)): H1, a phase-flip-only recipe misses its target; H2, co-optimising cat size saves at least 20 percent against the best fixed size at one or more targets and reaches targets that fixed sizes cannot; H3, the physical-level first stage never lowers the optimum at the default point.

## Results in detail

**Validation (`results/validation_filter.csv`, `results/validation_repcode.csv`).** Over 5 sampling seeds the filter's output error agrees with the exact enumeration (largest standardised deviation 1.76 over the points with p above 0.05; leading coefficient 35.1 at p = 1e-3, matching the 35 undetected weight-3 patterns), and the repetition-code majority vote agrees with the binomial formula.

![Validation of the exact filter and the repetition code by sampling](figures/fig1_validation.png)

*Figure 2. Exact enumeration (lines) and sampling mean with one standard deviation over 5 seeds (bands) agree for the 15-to-1 filter and the majority vote.*

**Cost versus quality (`results/pareto_front.csv`).** Of the 8355 designs, 109 lie on the Pareto front of volume against output error.

![Scatter of volume against output error for all designs with the Pareto front](figures/fig2_pareto.png)

*Figure 3. Going down the Pareto front, the first two-level design appears at output error 4.0e-5 and the first three-level design at 5.3e-10.*

**Robustness to assumptions (`results/robustness_seeds.csv`, 5 assumption seeds, mean and standard deviation of volume in qubit-cycles; "n/a" means at least one seed could not reach the target).**

| Target | Co-optimised | Fixed n = 12 | Fixed n = 16 | Fixed n = 20 |
|---|---|---|---|---|
| 1e-4 | 1925 +- 608 | 2374 +- 1137 | 3272 +- 1318 | 7765 +- 8114 |
| 1e-6 | 19068 +- 2120 | 19068 +- 2120 | 20445 +- 2480 | 23604 +- 2846 |
| 1e-9 | 48871 +- 21303 | n/a | 48871 +- 21303 | 57755 +- 19922 |
| 1e-12 | 192155 +- 150408 | n/a | n/a | 192155 +- 150408 |
| 1e-15 | 355753 +- 46722 | n/a | n/a | 355753 +- 46722 |

The optimal cat size is 10, 12, 16, 20, 20 for the five targets in every seed (standard deviation 0.0 on the 2-step grid).

![Volume against target for co-optimised and fixed cat sizes with seed bands, and the optimal design choices](figures/fig4_envelope.png)

*Figure 4. The optimal cat size and last-level distance rise as the target tightens (cat size saturates at 20); fixed cat sizes drop out of the feasible set one by one.*

**Bit-flip prefactor sweep (`results/bitflip_prefactor_sweep.csv`).** Raising eps0 from 1e-4 to 1e4 moves the optimal cat size at target 1e-9 from 12 to 22 and the volume from 2.83e4 to 6.01e4 qubit-cycles.

**Search baselines (`results/main_comparison.csv`).** Random search with 300 evaluations found a feasible design in 5 of 5 seeds at every target, but its volume relative to the exhaustive optimum was 6.99 +- 9.23, 1.63 +- 0.45, 1.97 +- 0.52, 1.15 +- 0.14 and 1.18 +- 0.13 for targets 1e-4 to 1e-15.

## Discussion

- **H1 is supported.** The bias-blind recipe at n = 4 (what a phase-flip-only optimiser picks) misses every target by a factor of at least 1.9e3. At n = 8 it misses all five targets; at n = 12 it passes 1e-4 and 1e-6 and misses the other three. Over the phase map the n = 8 recipe misses its target in 188 of 196 cells.
- **H2 is supported at one end only.** At target 1e-4 the co-optimised design uses 1.17e3 qubit-cycles against 2.57e3 for the best fixed size (a saving of 54 percent), and for 1e-12 and below only n = 20 reaches the target. But when a fixed size happens to equal the optimum the saving is zero: the median ratio over 184 comparable cells is 1.0, 10 cells exceed 1.2 and 6 exceed 2. The headline benefit is feasibility and avoiding a wrong operating point, not a large volume gain.
- **H3 is falsified.** At the five default targets the physical-level first stage never changes the optimum, but across the phase map it is optimal in 54 of 196 cells and removing it costs up to 7.4x volume (median 1.0x). The unfolded stage matters in particular regions rather than nowhere.
- **Negative results.** Single-level factories reach none of the targets of 1e-6 and below; two-level factories reach none of 1e-12 and below. 11 of 196 grid cells (phase-flip rate of 3.0e-4 or more with deep targets) are infeasible for every design in the grid.

## Limitations

- The device model (scaling laws, constants, 11 patches, 6 d cycles per round, injection error) is assumed; conclusions are about trends, not absolute volumes.
- Bit flips are treated as unfiltered and additive, a conservative choice; real factories may detect some of them.
- Code-capacity-style majority voting with perfect syndromes is used for the repetition code; measurement errors and the spatial layout and routing of the 11 patches are not simulated at circuit level, and no stabiliser-circuit simulator is used.
- Distances above 25 and cat sizes above 32 are not searched; the grid is coarse (steps of 2).
- One protocol (15-to-1) is modelled; multi-output, qubit-recycling and LDPC-based factories are not.

## Future work and the path to hardware

Replace the phenomenological patch model with circuit-level simulation of the compiled factory (stabiliser simulators handle the Clifford part), measure the real bit-flip and phase-flip rates versus cat size on a device to calibrate g, p_floor and eps0, add placement and connectivity constraints in the spirit of exact qubit-mapping search (Valois et al., 2027, doi:10.1007/978-3-032-35248-4_37), and extend the design space to other protocols and to LDPC-code layouts. Measuring only the checks that matter (Matsumoto, 2027, doi:10.1007/s40314-026-03881-4) is a natural cost reduction to test inside the factory.

## Reproducibility

```bash
pip install -r requirements.txt
python -m pytest -q                      # 7 tests, under a second
python experiments/run_all.py            # full results: about 70-80 s
python experiments/run_all.py --quick    # smoke run, writes to results_quick/ and figures_quick/
```

Measured on Windows 11, Python 3.11.9, 16 central processing unit (CPU) threads, no graphics card used: the full run took 69.1 s (`results/summary.json`). Only numpy, scipy and matplotlib are needed. The continuous-integration workflow runs the tests and the quick run on ubuntu-latest.

## Project structure

```
src/catfactory/    params.py repcode.py distill15.py factory.py search.py plotting.py
experiments/       run_all.py (one command reproduces every file below)
tests/             test_catfactory.py
results/           comma-separated values and summary.json (JavaScript Object Notation)
figures/           fig1_validation.png fig2_pareto.png fig3_phase.png fig4_envelope.png
docs/              RESEARCH_GAP.md METHOD.md
```

## Related work by the author

- [repetition-code-breakeven-map](https://github.com/pradeepdegalaroyal/repetition-code-breakeven-map): break-even margin of a bit-flip repetition-code memory with an exact space-time decoder.
- [erasure-local-stabiliser-measurements](https://github.com/pradeepdegalaroyal/erasure-local-stabiliser-measurements): how many stabiliser measurements erasure recovery needs on toric and bivariate bicycle codes.

## Citation

```bibtex
@software{degala_catfactory_2026,
  author  = {Degala, Chenchupradeep},
  title   = {Cat-qubit magic state factory costing: the bit-flip floor decides the design},
  year    = {2026},
  version = {0.1.0},
  url     = {https://github.com/pradeepdegalaroyal/cat-qubit-magic-state-factory-costing},
  license = {MIT}
}
```

MIT license (`LICENSE`). Machine-readable citation metadata is in `CITATION.cff`.
