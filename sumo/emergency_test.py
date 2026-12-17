import traci

traci.start([
    "sumo",
    "-c", "simulation.sumocfg"
])

print("Checking vehicle information...")

for step in range(100):

    traci.simulationStep()

    vehicle_ids = traci.vehicle.getIDList()

    if vehicle_ids:
        for vehicle in vehicle_ids[:5]:
            print(
                "Vehicle ID:", vehicle,
                "| Type:", traci.vehicle.getTypeID(vehicle),
                "| Road:", traci.vehicle.getRoadID(vehicle)
            )

traci.close()

print("Vehicle information check completed!")