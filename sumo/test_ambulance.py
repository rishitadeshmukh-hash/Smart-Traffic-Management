import traci

traci.start([
    "sumo",
    "-c", "simulation.sumocfg"
])

print("Checking for ambulance...")

found = False

for step in range(100):
    traci.simulationStep()

    if "ambulance" in traci.vehicle.getIDList():
        print("Ambulance detected!")
        print("Vehicle ID:", "ambulance")
        print("Vehicle Type:", traci.vehicle.getTypeID("ambulance"))
        print("Current Road:", traci.vehicle.getRoadID("ambulance"))
        found = True
        break

traci.close()

if not found:
    print("Ambulance was not detected.")

print("Test completed!")