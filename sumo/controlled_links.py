import traci

traci.start([
    "sumo",
    "-c", "simulation.sumocfg"
])

tls_id = "A1"

links = traci.trafficlight.getControlledLinks(tls_id)

for index, link_group in enumerate(links):
    print("\nSignal Index:", index)

    for link in link_group:
        print("Incoming:", link[0])
        print("Outgoing:", link[1])

traci.close()