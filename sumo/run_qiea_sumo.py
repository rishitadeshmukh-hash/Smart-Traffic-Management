import traci
import json
from pathlib import Path
from qiea import optimize_traffic

print("Starting Smart Traffic Simulation...")

config_path = Path(__file__).resolve().parent / "simulation.sumocfg"

traci.start([
    r"C:\Program Files\SUMO\bin\sumo.exe",
    "-c", str(config_path)
])

tls_id = "A1"

ns_lanes = ["B2A1_0", "B4A1_0"]
ew_lanes = ["B1A1_0", "B3A1_0"]

ambulance_detected = False
ambulance_direction = "Not detected"
priority_axis = None

direction_map = {
    "B1A1": "East",
    "B2A1": "North",
    "B3A1": "West",
    "B4A1": "South"
}

# Step 1: Detect ambulance and its approach direction
for step in range(100):
    traci.simulationStep()

    if "ambulance" in traci.vehicle.getIDList():
        ambulance_detected = True

        route_edges = traci.vehicle.getRoute("ambulance")

        if route_edges:
            starting_edge = route_edges[0]

            if starting_edge in direction_map:
                ambulance_direction = direction_map[starting_edge]

                if ambulance_direction in ["North", "South"]:
                    priority_axis = "NS"
                else:
                    priority_axis = "EW"

                break

print("Ambulance detected:", ambulance_detected)
print("Ambulance direction:", ambulance_direction)

# Step 2: Collect traffic data
ns_vehicles = sum(
    traci.lane.getLastStepVehicleNumber(lane)
    for lane in ns_lanes
)

ew_vehicles = sum(
    traci.lane.getLastStepVehicleNumber(lane)
    for lane in ew_lanes
)

ns_waiting = sum(
    traci.lane.getWaitingTime(lane)
    for lane in ns_lanes
)

ew_waiting = sum(
    traci.lane.getWaitingTime(lane)
    for lane in ew_lanes
)

print("Live traffic data collected!")

# Step 3: Normal QIEA optimization
ns_green, ew_green, cost = optimize_traffic(
    ns_vehicles,
    ew_vehicles,
    ns_waiting,
    ew_waiting
)

print("Normal QIEA timings:", ns_green, ew_green)

# Step 4: Apply small emergency vehicle preference
ambulance_bonus = 5

if priority_axis == "NS":
    ns_green = min(50, ns_green + ambulance_bonus)
    ew_green = 60 - ns_green

elif priority_axis == "EW":
    ns_green = max(10, ns_green - ambulance_bonus)
    ew_green = 60 - ns_green

print("Final optimized timings:")
print("North-South:", ns_green)
print("East-West:", ew_green)

# Step 5: Update SUMO traffic signal
programs = traci.trafficlight.getAllProgramLogics(tls_id)
logic = programs[0]
phases = list(logic.phases)

phases[0].duration = float(ns_green)
phases[2].duration = float(ew_green)

logic.phases = phases
traci.trafficlight.setProgramLogic(tls_id, logic)

# Step 6: Continue simulation
for step in range(200):
    traci.simulationStep()

total_vehicles = traci.simulation.getDepartedNumber()

traci.close()

# Step 7: Save results
results = {
    "ns_vehicles": ns_vehicles,
    "ew_vehicles": ew_vehicles,
    "ns_waiting": round(ns_waiting, 2),
    "ew_waiting": round(ew_waiting, 2),
    "ns_green": ns_green,
    "ew_green": ew_green,
    "cost": round(cost, 2),
    "ambulance_detected": ambulance_detected,
    "ambulance_direction": ambulance_direction,
    "priority_axis": priority_axis,
    "ambulance_green_bonus": (
        ambulance_bonus if ambulance_detected else 0
    ),
    "departed_vehicles": total_vehicles
}

output_file = (
    Path(__file__).resolve().parent.parent
    / "traffic_results.json"
)

with open(output_file, "w") as file:
    json.dump(results, file, indent=4)

print("\nSimulation completed!")
print("Results saved to traffic_results.json")
print(results)