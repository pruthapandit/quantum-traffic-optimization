# Quantum Traffic Optimization
Evaluating whether a Quantum-Inspired Genetic Algorithm (QIGA) improves traffic signal performance over a classical baseline on a real-world San Jose OpenStreetMap (OSM) network simulated in SUMO via TraCI.

## Key Finding
**QIGA underperformed the classical baseline on the real-world San Jose network.** While metaheuristics can converge mathematically in idealized settings, physical network dynamics—such as queue spillbacks, spatial asymmetry, and signal-timing constraints—limit real-world gains. Current work analyzes these failure modes and defines where targeted refinements may still be useful.

## Comparison Overview
### Experiment 1: Idealized Synthetic Grids
![Synthetic Grid Scalability](phase-2-sumo/multi_grid_scalability_chart.png)
*In idealized 3×3, 4×4, and 5×5 grid topologies, Dynamic QIGA rapidly converges to lower total network delay than the classical baseline.*

### Experiment 2: Real-World San Jose OSM Network
![QIGA vs. Classical Baseline Comparison](phase-2-sumo/san_jose_comparative_performance.png)
*On real-world OpenStreetMap geometry in SUMO, QIGA incurs higher halting delay and slightly lower average vehicle speed than fixed-time control.*

* **Metrics evaluated:** Average speed, halting delay, and optimization/simulation behavior across test runs.

## Repository Structure
* `phase-1-prototype/` — Early prototype scripts and mathematical formulation notes.
* `phase-2-sumo/` — SUMO configuration, TraCI experiment scripts, and benchmarking code.
* `trips.trips.xml` — Traffic demand/trip definitions used in simulation runs.
* `README.md` — Project overview, findings, and setup guide.

## Setup & Usage
1. Install Python 3 and core Python dependencies:
   ```bash
   pip install networkx numpy matplotlib
2. Install [Eclipse SUMO](https://eclipse.dev/sumo/) and ensure `SUMO_HOME` is configured in your environment (SUMO's `traci` and `sumolib` packages come bundled with the installation).
3. Navigate to `phase-2-sumo/` and run the comparative benchmark script:
   ```bash
   cd phase-2-sumo
   python run_comparative_experiment.py

## Scope & Future Work
This repository focuses on a real-world San Jose OSM network baseline to diagnose why QIGA struggles under physical traffic constraints. Future extensions include testing additional intersection topologies and evaluating targeted algorithm refinements.
