import traci

direction_map = {
    "B1A1": "East",
    "B2A1": "North",
    "B3A1": "West",
    "B4A1": "South"
}

traci.start([
    "sumo",
    "-c", "simulation.sumocfg"
])

print("Monitoring emergency vehicle...")

for step in range(100):
    traci.simulationStep()

    if "ambulance" in traci.vehicle.getIDList():
        road = traci.vehicle.getRoadID("ambulance")

        if road in direction_map:
            print("Emergency vehicle detected!")
            print("Approaching from:", direction_map[road])
            break

traci.close()
print("Direction detection completed!")