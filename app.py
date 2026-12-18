import streamlit as st
import subprocess
import sys
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
SUMO_FOLDER = PROJECT / "sumo"

st.set_page_config(
    page_title="Smart Traffic Management",
    page_icon="🚦",
    layout="wide"
)

st.title("🚦 Smart Traffic Signal Optimization")
st.write("Explainable Quantum-Inspired Optimization with Emergency Vehicle Detection")

st.header("Traffic Configuration")

col1, col2 = st.columns(2)

with col1:
    north = st.number_input("North vehicles", 0, 200, 15)
    south = st.number_input("South vehicles", 0, 200, 15)

with col2:
    east = st.number_input("East vehicles", 0, 200, 25)
    west = st.number_input("West vehicles", 0, 200, 5)

    st.subheader("🚑 Emergency Vehicle Configuration")

add_ambulance = st.checkbox("Include Emergency Vehicle", value=False)

ambulance_direction = st.selectbox(
    "Select Ambulance Direction",
    ["North", "South", "East", "West"],
    disabled=not add_ambulance
)

total = north + south + east + west

st.metric("Total configured vehicles", total)

if st.button("🚀 Run Simulation", type="primary"):
    try:
        with st.spinner("Generating traffic and running SUMO..."):

            generate = subprocess.run(
                [
                    sys.executable,
                    str(SUMO_FOLDER / "generate_traffic.py"),
                    "--north", str(north),
                    "--south", str(south),
                    "--east", str(east),
                    "--west", str(west),
                    "--ambulance", "yes" if add_ambulance else "no",
                    "--ambulance-direction", ambulance_direction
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
                st.error("SUMO simulation failed.")
                st.code(simulation.stderr or simulation.stdout)
                st.stop()

        results_file = PROJECT / "traffic_results.json"

        if not results_file.exists():
            st.error("Simulation results file was not created.")
            st.stop()

        with open(results_file, "r") as file:
            results = json.load(file)

        st.success("Simulation completed successfully!")

        st.subheader("Traffic Information")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("NS observed vehicles", results["ns_vehicles"])
        c2.metric("EW observed vehicles", results["ew_vehicles"])
        c3.metric("NS waiting time", f'{results["ns_waiting"]} sec')
        c4.metric("EW waiting time", f'{results["ew_waiting"]} sec')

        st.subheader("QIEA Optimized Signal Timings")

        c1, c2, c3 = st.columns(3)

        c1.metric("North-South Green", f'{results["ns_green"]} sec')
        c2.metric("East-West Green", f'{results["ew_green"]} sec')
        c3.metric("Estimated Cost", results["cost"])

        st.subheader("🚑 Emergency Vehicle Detection")

        if results["ambulance_detected"]:
          st.success("Emergency Vehicle Detected!")

          col1, col2 = st.columns(2)

          col1.metric("Vehicle Type", "Ambulance")
          col2.metric(
            "Approaching Direction",
            results["ambulance_direction"]
          )

          st.write(
              "The system identified an ambulance approaching "
               f"from the {results['ambulance_direction']} direction."
            )

        else:
         st.warning("No emergency vehicle detected.")

        
        st.subheader("Explainable AI - Decision Explanation")

        from explainability import explain_decision

        explanation_data = {
            "ns_demand": results["ns_vehicles"],
            "ew_demand": results["ew_vehicles"],
            "ns_wait": results["ns_waiting"],
            "ew_wait": results["ew_waiting"]
        }

        explanations = explain_decision(
            explanation_data,
            results["ns_green"],
            results["ew_green"],
            results.get("priority_axis")
        )

        for explanation in explanations:
            st.write("• " + explanation)

        st.subheader("Configured Traffic")

        st.write({
            "North": north,
            "South": south,
            "East": east,
            "West": west,
            "Total": total
        })

        st.caption(
            "Observed vehicle counts are measurements during the "
            "simulation, not the total configured vehicle counts."
        )

    except Exception as error:
        st.error(f"Error: {error}")

st.divider()
st.caption("Smart Traffic Management | QIEA + XAI + SUMO")