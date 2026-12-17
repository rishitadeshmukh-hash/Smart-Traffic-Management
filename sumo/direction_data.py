import traci
import pandas as pd

data = []

north_south_lanes = ["B2A1_0", "B4A1_0"]
east_west_lanes = ["B1A1_0", "B3A1_0"]

traci.start([
    "sumo",
    "-c", "simulation.sumocfg"
])

print("Collecting direction-wise traffic data...")

for step in range(300):
    traci.simulationStep()

    ns_vehicles = []
    ew_vehicles = []

    for lane in north_south_lanes:
        ns_vehicles.extend(
            traci.lane.getLastStepVehicleIDs(lane)
        )

    for lane in east_west_lanes:
        ew_vehicles.extend(
            traci.lane.getLastStepVehicleIDs(lane)
        )

    ns_waiting = sum(
        traci.vehicle.getWaitingTime(v)
        for v in ns_vehicles
    )

    ew_waiting = sum(
        traci.vehicle.getWaitingTime(v)
        for v in ew_vehicles
    )

    data.append({
        "Step": step,
        "NS_Vehicles": len(ns_vehicles),
        "EW_Vehicles": len(ew_vehicles),
        "NS_Waiting_Time": ns_waiting,
        "EW_Waiting_Time": ew_waiting
    })

traci.close()

df = pd.DataFrame(data)
df.to_csv("direction_traffic_data.csv", index=False)

print("Direction-wise data saved successfully!")
print(df.head())