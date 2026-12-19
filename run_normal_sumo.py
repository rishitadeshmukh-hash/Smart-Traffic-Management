import traci
import json
from pathlib import Path
from qiea import optimize_traffic

print("Starting Four-Direction Smart Traffic Simulation...")

config_path = Path(__file__).resolve().parent / "simulation.sumocfg"

traci.start([
    r"C:\Program Files\SUMO\bin\sumo.exe",
    "-c", str(config_path)
])

tls_id = "A1"

lanes = {
    "North": "B2A1_0",
    "East": "B1A1_0",
    "South": "B4A1_0",
    "West": "B3A1_0"
}

direction_map = {
    "B1A1": "East",
    "B2A1": "North",
    "B3A1": "West",
    "B4A1": "South"
}

# Collect unique vehicles during the observation period
seen_vehicles = {d: set() for d in lanes}
waiting_total = {d: 0.0 for d in lanes}

ambulance_detected = False
ambulance_direction = "Not detected"

OBSERVATION_STEPS = 150

for step in range(OBSERVATION_STEPS):
    traci.simulationStep()

    for vehicle_id in traci.vehicle.getIDList():
        route = traci.vehicle.getRoute(vehicle_id)

        if route:
            direction = direction_map.get(route[0])

            if direction:
                seen_vehicles[direction].add(vehicle_id)

        if vehicle_id == "ambulance":
            ambulance_detected = True

            if route:
                ambulance_direction = direction_map.get(
                    route[0], "Not detected"
                )

    for direction, lane in lanes.items():
        waiting_total[direction] += traci.lane.getWaitingTime(lane)

vehicles = {
    d: len(seen_vehicles[d]) for d in lanes
}

waiting = {
    d: round(waiting_total[d] / OBSERVATION_STEPS, 2)
    for d in lanes
}

print("Ambulance:", ambulance_detected, ambulance_direction)
print("Observed unique vehicles:", vehicles)
print("Average waiting information:", waiting)

# Four-direction QIEA optimization
green_times = {
    "North":11,
    "South":11,
    "East":11,
    "West":11
}

original_green_times = green_times.copy()

print("\nBefore Emergency Priority:")
print(green_times)



print("\nAfter Emergency Priority:")
print(green_times)
print("Optimized green timings:", green_times)

# Four independent signal phases
indexes = {
    "North": [0, 1, 2, 3],
    "East": [4, 5, 6, 7],
    "South": [8, 9, 10, 11],
    "West": [12, 13, 14, 15]
}

logic = traci.trafficlight.getAllProgramLogics(tls_id)[0]
phases = []

# Four independent directional signals
for direction in ["North", "East", "South", "West"]:

    # Green phase
    state = ["r"] * 16

    for index in indexes[direction]:
        state[index] = "G"

    phases.append(
        traci.trafficlight.Phase(
            float(green_times[direction]),
            "".join(state)
        )
    )

    # Yellow phase
    yellow = ["r"] * 16

    for index in indexes[direction]:
        yellow[index] = "y"

    phases.append(
        traci.trafficlight.Phase(3, "".join(yellow))
    )

    # All-red clearance
    phases.append(
        traci.trafficlight.Phase(1, "r" * 16)
    )

logic.phases = phases

traci.trafficlight.setProgramLogic(tls_id, logic)
traci.trafficlight.setPhase(tls_id, 0)
# Complete simulation
total_departed = 0
total_arrived = 0

while traci.simulation.getMinExpectedNumber() > 0:
    traci.simulationStep()
    total_departed += traci.simulation.getDepartedNumber()
    total_arrived += traci.simulation.getArrivedNumber()

traci.close()

# Optimization cost
cost = sum(
    vehicles[d] * (60 - green_times[d]) / green_times[d]
    + waiting[d] * 0.5
    for d in lanes
)

results = {
    "original_green_times":original_green_times,
    "vehicles": vehicles,
    "waiting": waiting,
    "green_times": green_times,
    "cost": round(cost, 2),
    "ambulance_detected": ambulance_detected,
    "ambulance_direction": ambulance_direction,
    "total_departed_vehicles": total_departed,
    "total_arrived_vehicles": total_arrived
}

output_file = (
    Path(__file__).resolve().parent.parent / "normal_results.json"
)

with open(output_file, "w") as file:
    json.dump(results, file, indent=4)

print("\nSimulation completed!")
print(results)