import streamlit as st
import subprocess
import sys
import json
from pathlib import Path

from explainability import explain_decision

PROJECT = Path(__file__).resolve().parent
SUMO_FOLDER = PROJECT / "sumo"

DIRECTIONS = ["North", "South", "East", "West"]

st.set_page_config(
    page_title="Smart Traffic Management",
    page_icon="🚦",
    layout="wide"
)

# Main heading
st.title("🚦 Smart Traffic Signal Optimization")
st.write(
    "Explainable Quantum-Inspired Optimization "
    "with Emergency Vehicle Priority"
)

st.divider()

# Traffic configuration
st.header("🚗 Traffic Configuration")

col1, col2 = st.columns(2)

with col1:
    north = st.number_input("North Vehicles", 0, 200, 15)
    south = st.number_input("South Vehicles", 0, 200, 15)

with col2:
    east = st.number_input("East Vehicles", 0, 200, 25)
    west = st.number_input("West Vehicles", 0, 200, 5)

configured = {
    "North": north,
    "South": south,
    "East": east,
    "West": west
}

total = sum(configured.values())
st.metric("Total Configured Vehicles", total)

# Emergency vehicle configuration
st.subheader("🚑 Emergency Vehicle Configuration")

add_ambulance = st.checkbox(
    "Include Emergency Vehicle",
    value=False
)

ambulance_direction = st.selectbox(
    "Select Ambulance Direction",
    DIRECTIONS,
    disabled=not add_ambulance
)

st.divider()

# Run simulation
if st.button("🚀 Run Simulation", type="primary"):

    try:
        with st.spinner("Generating traffic and running simulation..."):

            generate = subprocess.run(
                [
                    sys.executable,
                    str(SUMO_FOLDER / "generate_traffic.py"),
                    "--north", str(north),
                    "--south", str(south),
                    "--east", str(east),
                    "--west", str(west),
                    "--ambulance",
                    "yes" if add_ambulance else "no",
                    "--ambulance-direction",
                    ambulance_direction
                ],
                cwd=str(PROJECT),
                capture_output=True,
                text=True
            )

            if generate.returncode != 0:
                st.error("Traffic generation failed.")
                st.code(generate.stderr or generate.stdout)
                st.stop()

            simulation = subprocess.run(
                [
                    sys.executable,
                    str(SUMO_FOLDER / "run_qiea_sumo.py")
                ],
                cwd=str(PROJECT),
                capture_output=True,
                text=True
            )

            if simulation.returncode != 0:
                st.error("Simulation failed.")
                st.code(simulation.stderr or simulation.stdout)
                st.stop()

            st.subheader("Simulation Summary")
            lines = simulation.stdout.splitlines()

            important=[
                line for line in lines
                if any (word in line for word in[
                    "Ambulance:"
                    "Observed unique vehicles:"
                    "Before Emergency Priority:"
                    "After Emergency Priority:"
                    "EMERGENCY PRIORITY ACTIVATED"
                    "3 seconds transferred",
                    "Optimized green timing:",
                    "Simulation completed!"

                ])or line.strip().startswith("{'North':")
            ]
            st.code("\n".join(important))

        # Read simulation results
        results_file = PROJECT / "traffic_results.json"

        if not results_file.exists():
            st.error("Results file not found.")
            st.stop()

        with open(results_file, "r") as file:
            results = json.load(file)

        st.success("Simulation Completed Successfully!")

        # Configured traffic
        st.header("📊 Configured Traffic")

        cols = st.columns(4)

        for col, direction in zip(cols, DIRECTIONS):
            col.metric(
                f"{direction} Configured",
                configured[direction]
            )

        # Actual observed traffic
        st.header("🚘 Observed Traffic Information")

        vehicles = results["vehicles"]
        waiting = results["waiting"]

        cols = st.columns(4)

        for col, direction in zip(cols, DIRECTIONS):
            col.metric(
                f"{direction} Vehicles",
                vehicles[direction]
            )
            col.caption(
                f"Waiting Time: {waiting[direction]} sec"
            )

        st.caption(
            "Observed vehicle counts represent unique vehicles detected "
            "during the initial 150 simulation steps. They may differ "
             "from configured vehicle counts."
            )

        # Optimized signal timings
        st.header("🚦 QIEA Optimized Signal Timings")

        green_times = results["green_times"]

        cols = st.columns(4)

        for col, direction in zip(cols, DIRECTIONS):
            col.metric(
                f"{direction} Green",
                f"{green_times[direction]} sec"
            )

        st.metric(
            "Estimated Optimization Cost",
            results["cost"]
        )

        st.caption(
            "The cost is a mathematical optimization score, "
            "not a monetary value."
        )

        # Ambulance detection
        st.header("🚑 Emergency Vehicle Detection")

        if results["ambulance_detected"]:

            st.success("Emergency Vehicle Detected!")

            col1, col2 = st.columns(2)

            col1.metric("Vehicle Type", "Ambulance")

            col2.metric(
                "Approaching Direction",
                results["ambulance_direction"]
            )

            st.write(
                f"Ambulance detected from "
                f"{results['ambulance_direction']}."
            )

        else:
            st.warning("No emergency vehicle detected.")

        # Explainable AI
        st.header("🧠 Explainable AI - Decision Explanation")

        explanations = explain_decision(
           vehicles=vehicles,
           waiting=waiting,
           green_times=green_times,
           ambulance_detected=results["ambulance_detected"],
           ambulance_direction=results["ambulance_direction"],
           original_green_times=results["original_green_times"]
        )

        for explanation in explanations:
          st.write("• " + explanation)

        # Simulation completion
        st.header("📈 Simulation Completion")

        col1, col2 = st.columns(2)

        col1.metric(
            "Vehicles Departed",
            results.get("total_departed_vehicles", "N/A")
        )

        col2.metric(
            "Vehicles Arrived",
            results.get("total_arrived_vehicles", "N/A")
        )

    except Exception as error:
        st.error(f"Error: {error}")

# Footer
st.divider()

st.caption(
    "Smart Traffic Management | QIEA + XAI + SUMO | "
    "B.Tech Research Project 2026"
)