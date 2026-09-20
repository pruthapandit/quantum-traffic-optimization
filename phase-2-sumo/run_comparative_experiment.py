import os
import sys
import csv

if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
else:
    sys.exit("Please declare environment variable 'SUMO_HOME' before running.")

import traci
from qiga_engine import QIGAEngine
from sumo_connector import (
    build_graph_from_sumo_net, 
    update_graph_from_sumo, 
    apply_qiga_signals_to_sumo, 
    reset_sumo_connection
)

def run_experiment_pass(mode="QIGA", steps=1500):
    # Reset internal tracker memory before pass starts
    reset_sumo_connection()

    cfg_file = "phase-2-sumo/sanjose.sumocfg"
    traci.start(["sumo", "-c", cfg_file, "--no-step-log", "true"])

    # Build enhanced graph topology
    graph = build_graph_from_sumo_net()
    logs = []

    print(f"Executing pass: [{mode} Mode] on Real San Jose Map ({steps} steps)...")

    step = 0
    CYCLE_BOUNDARY = 90  # Execute optimization every 90 seconds (full signal cycle)

    while step <= steps:
        traci.simulationStep()

        # Execute dynamic signal updates during QIGA mode on cycle boundaries
        if mode == "QIGA" and step > 0 and step % CYCLE_BOUNDARY == 0:
            updated_graph = update_graph_from_sumo(graph)
            engine = QIGAEngine(updated_graph, pop_size=25, delta_theta=0.04 * 3.14159)
            best_delay, best_plan_dict, _ = engine.run_optimization(generations=25)
            
            # Apply optimized plan dictionary
            apply_qiga_signals_to_sumo(best_plan_dict)

        # Collect global network telemetry
        sumo_edges = traci.edge.getIDList()
        total_delay = 0.0
        total_speed = 0.0
        active_edges = 0

        for edge_id in sumo_edges:
            if not edge_id.startswith(":"):  # Exclude internal junction connectors
                v_num = traci.edge.getLastStepVehicleNumber(edge_id)
                mean_spd = traci.edge.getLastStepMeanSpeed(edge_id)
                if v_num > 0:
                    total_delay += traci.edge.getLastStepHaltingNumber(edge_id) * 5.0
                    total_speed += mean_spd
                    active_edges += 1

        avg_speed = (total_speed / active_edges) if active_edges > 0 else 0.0

        logs.append({
            'step': step,
            'mode': mode,
            'halting_delay': total_delay,
            'avg_speed_mps': avg_speed
        })

        if step % 100 == 0:
            print(f"Step {step:03d}/{steps} | Mode: {mode} | Halting Delay: {total_delay:.1f}s | Avg Speed: {avg_speed:.2f} m/s")

        step += 1

    traci.close()
    return logs

def execute_comparative_benchmark():
    output_csv = "phase-2-sumo/simulation_results.csv"

    # Pass 1: Fixed-Time Baseline
    baseline_logs = run_experiment_pass(mode="Fixed-Time", steps=1500)

    # Pass 2: Dynamic QIGA Optimization
    qiga_logs = run_experiment_pass(mode="QIGA", steps=1500)

    # Export combined metrics to CSV
    fieldnames = ['step', 'mode', 'halting_delay', 'avg_speed_mps']
    with open(output_csv, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(baseline_logs + qiga_logs)

    print(f"Benchmark Complete! Telemetry logged to '{output_csv}'.")

if __name__ == '__main__':
    execute_comparative_benchmark()