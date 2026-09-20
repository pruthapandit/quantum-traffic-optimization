import os
import sys
import networkx as nx

if "SUMO_HOME" in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
else:
    sys.exit("Please declare environment variable 'SUMO_HOME' before running.")

import traci

_last_phases = {}

def reset_sumo_connection():
    # Resets internal phase state memory between simulation runs
    global _last_phases
    _last_phases.clear()

def build_graph_from_sumo_net():
    # Builds a NetworkX graph with physical OSM attributes (lane counts, speed limits)
    G = nx.DiGraph()
    tls_ids = traci.trafficlight.getIDList()

    for tls_id in tls_ids:
        try:
            controlled_lanes = list(set(traci.trafficlight.getControlledLanes(tls_id)))
            total_lanes = len(controlled_lanes)
            
            # Fetch max speed limit across controlled lanes
            speeds = [traci.lane.getMaxSpeed(lane) for lane in controlled_lanes] if controlled_lanes else [13.89]
            max_speed = max(speeds) if speeds else 13.89

            G.add_node(
                tls_id, 
                num_lanes=total_lanes, 
                speed_limit=max_speed,
                controlled_lanes=controlled_lanes
            )
        except traci.exceptions.TraCIException:
            G.add_node(tls_id, num_lanes=2, speed_limit=13.89, controlled_lanes=[])

    return G

def update_graph_from_sumo(graph):
    # Updates node queue metrics using actual halting vehicle counts from SUMO
    for tls_id in graph.nodes():
        try:
            controlled_lanes = graph.nodes[tls_id].get('controlled_lanes', [])
            if not controlled_lanes:
                controlled_lanes = set(traci.trafficlight.getControlledLanes(tls_id))

            halting_count = sum(traci.lane.getLastStepHaltingNumber(lane) for lane in controlled_lanes)
            occupancy = sum(traci.lane.getLastStepOccupancy(lane) for lane in controlled_lanes) / max(1, len(controlled_lanes))

            graph.nodes[tls_id]['queue_length'] = halting_count
            graph.nodes[tls_id]['occupancy'] = occupancy
        except traci.exceptions.TraCIException:
            graph.nodes[tls_id]['queue_length'] = 0
            graph.nodes[tls_id]['occupancy'] = 0.0

    return graph

def apply_qiga_signals_to_sumo(optimized_splits_dict):
    # Applies optimized green phase split ratios dynamically without interrupting active yellow transitions or resetting phase sequences prematurely
    global _last_phases
    CYCLE_LENGTH = 90.0  # Total cycle duration (seconds)

    for tls_id in traci.trafficlight.getIDList():
        try:
            current_phase = traci.trafficlight.getPhase(tls_id)
            last_phase = _last_phases.get(tls_id, None)

            # Check if junction has transitioned to a new phase
            if current_phase != last_phase:
                _last_phases[tls_id] = current_phase
                state = traci.trafficlight.getRedYellowGreenState(tls_id)

                # Only apply duration override to major green phases ('G' or 'g'), skipping yellow ('y')
                if ('G' in state or 'g' in state) and ('y' not in state and 'Y' not in state):
                    split_ratio = optimized_splits_dict.get(tls_id, 0.5)
                    
                    # Bound green duration strictly between 15s and 65s
                    green_duration = max(15.0, min(65.0, CYCLE_LENGTH * float(split_ratio)))
                    traci.trafficlight.setPhaseDuration(tls_id, green_duration)
        except (traci.exceptions.TraCIException, KeyError, ValueError):
            pass