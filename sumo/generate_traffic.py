import random
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--north", type=int, default=15)
parser.add_argument("--south", type=int, default=15)
parser.add_argument("--east", type=int, default=25)
parser.add_argument("--west", type=int, default=5)

parser.add_argument("--ambulance", choices=["yes", "no"], default="no")
parser.add_argument(
    "--ambulance-direction",
    choices=["North", "South", "East", "West"],
    default="West"
)

args = parser.parse_args()

counts = {
    "North": args.north,
    "South": args.south,
    "East": args.east,
    "West": args.west
}

if any(value < 0 for value in counts.values()):
    raise ValueError("Vehicle counts cannot be negative.")

SIMULATION_DURATION = 240
random.seed(42)

routes = {
    "North": [("B2A1", "A1B3"), ("B2A1", "A1B4")],
    "South": [("B4A1", "A1B2"), ("B4A1", "A1B1")],
    "East": [("B1A1", "A1B4"), ("B1A1", "A1B3")],
    "West": [("B3A1", "A1B1"), ("B3A1", "A1B2")]
}

traffic = []

for direction, count in counts.items():
    for _ in range(count):
        traffic.append(random.choice(routes[direction]))

random.shuffle(traffic)

# Add emergency vehicle
if args.ambulance == "yes":
    ambulance_routes = {
        "North": ("B2A1", "A1B3"),
        "South": ("B4A1", "A1B2"),
        "East": ("B1A1", "A1B4"),
        "West": ("B3A1", "A1B1")
    }

    ambulance_route = ambulance_routes[args.ambulance_direction]

root = ET.Element("routes")
total = len(traffic)

for i, edges in enumerate(traffic):
    depart = i * SIMULATION_DURATION / max(total, 1)

    vehicle = ET.SubElement(
        root, "vehicle",
        {"id": f"car_{i}", "depart": f"{depart:.2f}"}
    )

    ET.SubElement(
        vehicle, "route",
        {"edges": " ".join(edges)}
    )

    


ET.indent(root, space="    ")

output = Path(__file__).resolve().parent / "vehicles.rou.xml"

ET.ElementTree(root).write(
    output,
    encoding="UTF-8",
    xml_declaration=True
)

# Generate emergency vehicle route file
emergency_root = ET.Element("routes")

if args.ambulance == "yes":

    ET.SubElement(
        emergency_root,
        "vType",
        {
            "id": "ambulanceType",
            "vClass": "emergency",
            "guiShape": "emergency",
            "color": "0,0,1",
            "maxSpeed": "20"
        }
    )

    ambulance = ET.SubElement(
        emergency_root,
        "vehicle",
        {
            "id": "ambulance",
            "type": "ambulanceType",
            "depart": "1.00"
        }
    )

    ET.SubElement(
        ambulance,
        "route",
        {"edges": " ".join(ambulance_route)}
    )

ET.indent(emergency_root, space="    ")

emergency_output = Path(__file__).resolve().parent / "emergency.rou.xml"

ET.ElementTree(emergency_root).write(
    emergency_output,
    encoding="UTF-8",
    xml_declaration=True
)

print("Emergency vehicle:", args.ambulance)
if args.ambulance == "yes":
    print("Ambulance direction:", args.ambulance_direction)


print("\nTRAFFIC GENERATED SUCCESSFULLY")
for direction, count in counts.items():
    print(f"{direction}: {count}")

print(f"Total vehicles: {total}")
