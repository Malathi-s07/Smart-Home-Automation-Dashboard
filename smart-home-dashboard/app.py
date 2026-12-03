"""Smart Home Automation Dashboard. Run with: streamlit run app.py"""
import numpy as np
import pandas as pd
import streamlit as st

from fusion import apply_fusion, decide
from preprocessing import preprocess
from sensors import ROOMS, SCENARIOS, generate_dataset, generate_reading
from test_fusion import run_tests

st.set_page_config(page_title="Smart Home Dashboard", layout="wide")
st.title("Simulated Smart Home Automation Dashboard")
st.caption("Software-only simulation. No real appliances are controlled. Not for real safety use.")

state = st.session_state
state.setdefault("history", [])
state.setdefault("running", False)
state.setdefault("rng", np.random.default_rng())

with st.sidebar:
    st.header("Controls")
    room = st.selectbox("Room", ROOMS)
    scenario = st.selectbox("Scenario", list(SCENARIOS))
    c1, c2, c3 = st.columns(3)
    if c1.button("Start"):
        state.running = True
    if c2.button("Pause"):
        state.running = False
    if c3.button("Reset"):
        state.running = False
        state.history = []
    step = st.button("Single step")
    st.subheader("Manual override")
    light_mode = st.radio("Light", ["Auto", "ON", "OFF"], horizontal=True)
    fan_mode = st.radio("Fan", ["Auto", "ON", "OFF"], horizontal=True)


def add_reading():
    reading = generate_reading(room, scenario, state.rng)
    state.history = (state.history + [{**reading, **decide(reading)}])[-500:]


if step:
    add_reading()

live_tab, analysis_tab, test_tab = st.tabs(["Live dashboard", "Data analysis", "Validation"])


@st.fragment(run_every=2 if state.running else None)
def live_view():
    if state.running:
        add_reading()
    rows = [r for r in state.history if r["room"] == room]
    st.write(f"Simulation: **{'running' if state.running else 'paused'}**")
    if not rows:
        st.info("Press Start or Single step to generate readings for this room.")
        return
    now = dict(rows[-1])
    if light_mode != "Auto":
        now["light_status"] = light_mode
    if fan_mode != "Auto":
        now["fan_status"] = fan_mode
    cols = st.columns(5)
    cols[0].metric("Temperature", f"{now['temperature']} °C")
    cols[1].metric("Humidity", f"{now['humidity']} %")
    cols[2].metric("Light", f"{now['light_intensity']} lux")
    cols[3].metric("Motion", "Detected" if now["motion"] else "None")
    cols[4].metric("Smoke level", now["smoke_level"])

    cols = st.columns(3)
    cols[0].metric("Light status", now["light_status"])
    cols[1].metric("Fan status", now["fan_status"])
    cols[2].metric("Alert status", now["alert_status"])

    show = {"EMERGENCY": st.error, "WARNING": st.warning, "NORMAL": st.success}[now["alert_status"]]
    show(now["reason"])
    if light_mode != "Auto" or fan_mode != "Auto":
        st.info("Manual override is active. The reason above describes the automatic decision.")

    history = pd.DataFrame(rows).set_index("timestamp")
    left, right = st.columns(2)
    left.subheader("Temperature and humidity")
    left.line_chart(history[["temperature", "humidity"]])
    right.subheader("Smoke level")
    right.line_chart(history[["smoke_level"]])
    st.subheader("Recent readings")
    st.dataframe(history.tail(10).iloc[::-1])


with live_tab:
    live_view()

with analysis_tab:
    upload = st.file_uploader("Upload a sensor CSV (optional)", type="csv")
    try:
        raw = pd.read_csv(upload) if upload else generate_dataset()
        clean, summary = preprocess(raw)
    except Exception as error:
        st.error(f"Could not read this file: {error}")
    else:
        st.subheader("Preprocessing summary")
        st.table(pd.DataFrame(summary.items(), columns=["step", "count"]))
        if clean.empty:
            st.warning("No valid rows remain after cleaning.")
        else:
            data = apply_fusion(clean)
            st.subheader("Descriptive statistics")
            st.dataframe(data[["temperature", "humidity", "light_intensity", "smoke_level"]]
                         .agg(["count", "mean", "median", "min", "max", "std"]).round(2))
            st.subheader("Average temperature and humidity over time")
            st.line_chart(data.groupby("timestamp")[["temperature", "humidity"]].mean())
            st.subheader("Device-state counts")
            for column, name in zip(st.columns(3), ["light_status", "fan_status", "alert_status"]):
                column.write(name)
                column.bar_chart(data[name].value_counts())
            st.download_button("Download processed CSV", data.to_csv(index=False),
                               "processed_sensor_data.csv", "text/csv")

with test_tab:
    results = pd.DataFrame(run_tests())
    passed = int((results["result"] == "PASS").sum())
    st.metric("Rule validation", f"{passed}/{len(results)} passed")
    st.dataframe(results, hide_index=True)
