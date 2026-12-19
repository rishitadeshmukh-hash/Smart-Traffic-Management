import json
import matplotlib.pyplot as plt
from pathlib import Path

project_path = Path(__file__).resolve().parent.parent

with open(project_path / "normal_results.json") as f:
    normal = json.load(f)

with open(project_path / "traffic_results.json") as f:
    qiea = json.load(f)

directions = ["North", "East", "South", "West"]

# GRAPH 1: Average waiting time
plt.figure(figsize=(9, 5))

plt.bar(
    [d + " Normal" for d in directions],
    [normal["average_waiting_seconds"][d] for d in directions],
    label="Normal Signal"
)

plt.bar(
    [d + " QIEA" for d in directions],
    [qiea["average_waiting_seconds"][d] for d in directions],
    label="QIEA Optimized"
)

plt.ylabel("Average stopped time (seconds)")
plt.title("Normal vs QIEA: Direction-wise Waiting Time")
plt.xticks(rotation=20)
plt.legend()
plt.tight_layout()
plt.savefig(project_path / "waiting_comparison.png", dpi=300)
plt.close()

# GRAPH 2: Average halting vehicles
plt.figure(figsize=(8, 5))

x = range(len(directions))
width = 0.35

plt.bar(
    [i - width/2 for i in x],
    [normal["actual_average_halting_vehicles"][d] for d in directions],
    width,
    label="Normal Signal"
)

plt.bar(
    [i + width/2 for i in x],
    [qiea["actual_average_halting_vehicles"][d] for d in directions],
    width,
    label="QIEA Optimized"
)

plt.xticks(list(x), directions)
plt.ylabel("Average number of halted vehicles")
plt.title("Average Halting Vehicles by Direction")
plt.legend()
plt.tight_layout()
plt.savefig(project_path / "halting_comparison.png", dpi=300)
plt.close()

# GRAPH 3: Green signal timings
plt.figure(figsize=(8, 5))

plt.bar(
    [i - width/2 for i in x],
    [normal["green_times"][d] for d in directions],
    width,
    label="Normal Signal"
)

plt.bar(
    [i + width/2 for i in x],
    [qiea["green_times"][d] for d in directions],
    width,
    label="QIEA Optimized"
)

plt.xticks(list(x), directions)
plt.ylabel("Green time (seconds)")
plt.title("Green Signal Time Comparison")
plt.legend()
plt.tight_layout()
plt.savefig(project_path / "green_time_comparison.png", dpi=300)
plt.close()

# GRAPH 4: Optimization cost
plt.figure(figsize=(6, 5))

plt.bar(
    ["Normal Signal", "QIEA Optimized"],
    [normal["cost"], qiea["cost"]]
)

plt.ylabel("Calculated objective cost")
plt.title("Optimization Cost Comparison")
plt.tight_layout()
plt.savefig(project_path / "cost_comparison.png", dpi=300)
plt.close()

print("All four comparison graphs created successfully!")