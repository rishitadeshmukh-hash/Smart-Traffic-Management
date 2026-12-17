import traci

traci.start([
    "sumo",
    "-c", "simulation.sumocfg"
])

TLS_ID = "A1"

EW_YELLOW = "rrrryyyyrrrryyyy"
traci.trafficlight.setPhase(TLS_ID,3)


NS_YELLOW = "yyyyrrrryyyyrrrr"
ALL_RED = "rrrrrrrrrrrrrrrr"
EW_GREEN = "rrrrGGggrrrrGGgg"

print("Emergency signal priority test started!")

try:
    ambulance_found = False

    for step in range(100):
        traci.simulationStep()

        if "ambulance" in traci.vehicle.getIDList():

            road = traci.vehicle.getRoadID("ambulance")

            if road == "B3A1":
                ambulance_found = True

                print("\nAmbulance detected from West!")

                normal_vehicles = [
                 v for v in traci.vehicle.getIDList()
                 if v != "ambulance"
                ]

                print("Normal vehicles present:", len(normal_vehicles))

                phase = traci.trafficlight.getPhase(TLS_ID)
                print("Current phase:", phase)

                if phase == 2:
                    print("East-West is already green.")

                elif phase in [0, 1]:
                    traci.trafficlight.setRedYellowGreenState(
                        TLS_ID, NS_YELLOW
                    )
                    print("North-South yellow activated.")

                    for _ in range(3):
                        traci.simulationStep()

                    traci.trafficlight.setRedYellowGreenState(
                        TLS_ID, ALL_RED
                    )
                    print("All-red clearance activated.")

                    for _ in range(2):
                        traci.simulationStep()

                elif phase == 3:
                    traci.trafficlight.setRedYellowGreenState(
                        TLS_ID, EW_YELLOW
                    )
                    print("East-West yellow activated.")

                    for _ in range(3):
                        traci.simulationStep()

                    traci.trafficlight.setRedYellowGreenState(
                        TLS_ID, ALL_RED
                    )
                    print("All-red clearance activated.")

                    for _ in range(2):
                        traci.simulationStep()

                else:
                    print("Unknown phase. Stopping test.")
                    break

                traci.trafficlight.setRedYellowGreenState(
                    TLS_ID, EW_GREEN
                )

                print("East-West green activated!")
                print("Ambulance has priority.")

                print("Monitoring normal traffic...")

                normal_vehicles = [
                  v for v in traci.vehicle.getIDList()
                   if v != "ambulance"
                ]

                print("Normal vehicles during priority:", len(normal_vehicles))

                total_waiting = sum(
                  traci.vehicle.getWaitingTime(v)
                  for v in normal_vehicles
                )

                print("Normal traffic waiting time:", total_waiting)

                # Wait for ambulance to cross the junction
                for _ in range(60):
                    traci.simulationStep()

                    if "ambulance" not in traci.vehicle.getIDList():
                        break

                    if traci.vehicle.getRoadID("ambulance") == "A1B1":
                        print("Ambulance crossed the junction!")
                        break

                # Restore the normal signal program
                traci.trafficlight.setProgram(TLS_ID, "0")
                traci.trafficlight.setPhase(TLS_ID, 2)

                print("Normal signal program restored!")
                break

    if not ambulance_found:
        print("Ambulance was not detected.")

finally:
    traci.close()

print("\nEmergency priority test completed!")