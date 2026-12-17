import traci
import pandas as pd

data = []

traci.start([
    "sumo",
    "-c", "simulation.sumocfg"
])

print("Collecting traffic data...")

for step in range(300):
    traci.simulationStep()

    vehicle_ids = traci.vehicle.getIDList()

    vehicle_count = len(vehicle_ids)

    total_waiting_time = sum(
        traci.vehicle.getWaitingTime(v)
        for v in vehicle_ids
    )

    data.append({
        "Step": step,
        "Vehicle_Count": vehicle_count,
        "Total_Waiting_Time": total_waiting_time
    })

traci.close()

df = pd.DataFrame(data)
df.to_csv("traffic_data.csv", index=False)

print("Data saved successfully!")
