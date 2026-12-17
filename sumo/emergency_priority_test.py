import traci

traci.start([
    "sumo",
    "-c", "simulation.sumocfg"
])

print("Testing emergency signal priority...")

for step in range(100):
    traci.simulationStep()

    if "ambulance" in traci.vehicle.getIDList():
        road = traci.vehicle.getRoadID("ambulance")
        phase = traci.trafficlight.getPhase("A1")

        print("Ambulance detected!")
        print("Current Road:", road)
        print("Current Signal Phase:", phase)

        if road == "B3A1":
            print("Ambulance is approaching from West.")

        break

traci.close()

print("Emergency priority test completed!")