# Quantum Traffic Optimization
Evaluating whether a Quantum-Inspired Genetic Algorithm (QIGA) improves traffic signal performance over a classical baseline on a real-world San Jose OpenStreetMap (OSM) network simulated in SUMO via TraCI.

## Key Finding
**QIGA underperformed the classical baseline on the real-world San Jose network.** While metaheuristics can converge mathematically in idealized settings, physical network dynamics—such as queue spillbacks, spatial asymmetry, and signal-timing constraints—limit real-world gains. Current work analyzes these failure modes and defines where targeted refinements may still be useful.

## Comparison Overview
![QIGA vs. Classical Baseline Comparison](phase-2-sumo/san_jose_comparative_performance.png)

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
