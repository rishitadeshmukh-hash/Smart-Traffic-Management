import traci

traci.start([
    "sumo",
    "-c", "simulation.sumocfg"
])

print("Traffic data collection started!")

for step in range(100):
    traci.simulationStep()

    vehicle_ids = traci.vehicle.getIDList()

    vehicle_count = len(vehicle_ids)

    total_waiting_time = sum(
        traci.vehicle.getWaitingTime(v)
        for v in vehicle_ids
    )

    print(
        "Step:", step,
        "| Vehicles:", vehicle_count,
        "| Total Waiting Time:", round(total_waiting_time, 2)
    )

traci.close()

print("Data collection completed!")