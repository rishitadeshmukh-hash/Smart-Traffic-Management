import traci
import json
from pathlib import Path

print("Starting Normal Four-Direction Traffic Simulation...")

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

# OBSERVATION STAGE
seen_vehicles = {d: set() for d in lanes}
waiting_total = {d: 0.0 for d in lanes}

OBSERVATION_STEPS = 150

for step in range(OBSERVATION_STEPS):
    traci.simulationStep()

    for vehicle_id in traci.vehicle.getIDList():
        route = traci.vehicle.getRoute(vehicle_id)

        if route:
            first_edge = route[0]

            direction_map = {
                "B1A1": "East",
                "B2A1": "North",
                "B3A1": "West",
                "B4A1": "South"
            }

            direction = direction_map.get(first_edge)

            if direction:
                seen_vehicles[direction].add(vehicle_id)

    for direction, lane in lanes.items():
        waiting_total[direction] += (
            traci.lane.getWaitingTime(lane)
        )

vehicles = {
    d: len(seen_vehicles[d]) for d in lanes
}

waiting = {
    d: round(waiting_total[d] / OBSERVATION_STEPS, 2)
    for d in lanes
}

print("Observed unique vehicles:", vehicles)
print("Average waiting information:", waiting)

# NORMAL FIXED-TIME SIGNAL
green_times = {
    "North": 11,
    "South": 11,
    "East": 11,
    "West": 11
}

original_green_times = green_times.copy()

print("\nNormal Fixed Green Timings:")
print(green_times)

# FOUR-DIRECTION SIGNAL PHASES
indexes = {
    "North": [0, 1, 2, 3],
    "East": [4, 5, 6, 7],
    "South": [8, 9, 10, 11],
    "West": [12, 13, 14, 15]
}

logic = traci.trafficlight.getAllProgramLogics(tls_id)[0]
phases = []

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

# PERFORMANCE EVALUATION
total_departed = 0
total_arrived = 0

actual_waiting_seconds = {d: 0.0 for d in lanes}
actual_vehicle_count = {d: set() for d in lanes}
actual_halting_steps = {d: 0 for d in lanes}

simulation_steps = 0

while traci.simulation.getMinExpectedNumber() > 0:

    traci.simulationStep()
    simulation_steps += 1

    total_departed += traci.simulation.getDepartedNumber()
    total_arrived += traci.simulation.getArrivedNumber()

    for direction, lane in lanes.items():

        vehicle_ids = traci.lane.getLastStepVehicleIDs(lane)

        for vehicle_id in vehicle_ids:

            actual_vehicle_count[direction].add(vehicle_id)

            speed = traci.vehicle.getSpeed(vehicle_id)

            if speed <= 0.1:
                actual_waiting_seconds[direction] += 1.0
                actual_halting_steps[direction] += 1

traci.close()

# ACTUAL AVERAGE WAITING TIME PER VEHICLE
average_waiting_seconds = {}

for direction in lanes:

    count = len(actual_vehicle_count[direction])

    average_waiting_seconds[direction] = round(
        actual_waiting_seconds[direction] / max(1, count), 2
    )

actual_average_halting_vehicles = {
    d: round(actual_halting_steps[d] / max(1, simulation_steps), 2)
    for d in lanes
}

print("\n--- NORMAL SIGNAL PERFORMANCE RESULTS ---")

print("Average waiting time per vehicle:",
      average_waiting_seconds)

print("Average halting vehicles:",
      actual_average_halting_vehicles)

print("Evaluation simulation steps:", simulation_steps)

# SAME OPTIMIZATION OBJECTIVE COST FOR COMPARISON
cost = sum(
    vehicles[d] * (60 - green_times[d]) / green_times[d]
    + waiting[d] * 0.5
    for d in lanes
)

# SAVE NORMAL RESULTS
results = {
    "original_green_times": original_green_times,
    "vehicles": vehicles,
    "waiting": waiting,
    "green_times": green_times,
    "cost": round(cost, 2),

    "actual_waiting_seconds": {
        d: round(actual_waiting_seconds[d], 2)
        for d in lanes
    },

    "average_waiting_seconds": average_waiting_seconds,

    "actual_average_halting_vehicles":
        actual_average_halting_vehicles,

    "actual_vehicle_count": {
        d: len(actual_vehicle_count[d])
        for d in lanes
    },

    "simulation_steps": simulation_steps,

    "ambulance_detected": False,
    "ambulance_direction": "Not detected",

    "total_departed_vehicles": total_departed,
    "total_arrived_vehicles": total_arrived
}

output_file = (
    Path(__file__).resolve().parent.parent / "normal_results.json"
)

with open(output_file, "w") as file:
    json.dump(results, file, indent=4)

print("\nNormal simulation completed!")
print(results)