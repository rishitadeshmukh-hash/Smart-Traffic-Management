import traci

traci.start([
    "sumo",
    "-c", "simulation.sumocfg"
])

tls_ids = traci.trafficlight.getIDList()

print("Traffic Light IDs:", tls_ids)

for tls in tls_ids:
    print("\nTraffic Light:", tls)

    logic = traci.trafficlight.getAllProgramLogics(tls)

    for program in logic:
        for phase in program.phases:
            print(
                "Duration:", phase.duration,
                "| Signal:", phase.state
            )

traci.close()
