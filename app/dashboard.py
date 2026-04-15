import os
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

LOG_FILE = "logs/events.csv"

st.set_page_config(
    page_title="Driver Drowsiness Dashboard",
    layout="wide",
)

st.title("Driver Drowsiness Detection Dashboard")
st.write("Monitor fatigue-related events, alerts, and recent activity.")

if not os.path.exists(LOG_FILE):
    st.warning("No log file found yet. Run the detection app first to generate logs.")
    st.stop()

try:
    df = pd.read_csv(LOG_FILE)
except Exception as e:
    st.error(f"Could not read log file: {e}")
    st.stop()

if df.empty:
    st.warning("Log file is empty. Run the detection app and trigger some events first.")
    st.stop()

# Parse timestamp safely
if "timestamp" in df.columns:
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

# Sidebar filters
st.sidebar.header("Filters")

event_types = sorted(df["event_type"].dropna().unique().tolist()) if "event_type" in df.columns else []
selected_events = st.sidebar.multiselect(
    "Select event types",
    options=event_types,
    default=event_types,
)

filtered_df = df.copy()

if selected_events and "event_type" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["event_type"].isin(selected_events)]

if filtered_df.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

# Metrics
total_events = len(filtered_df)
blink_events = (filtered_df["event_type"] == "blink").sum() if "event_type" in filtered_df.columns else 0
yawn_events = (
    filtered_df["event_type"].isin(["yawn", "yawn_alert"]).sum()
    if "event_type" in filtered_df.columns
    else 0
)
drowsy_events = (
    filtered_df["event_type"] == "drowsiness_alert"
).sum() if "event_type" in filtered_df.columns else 0
high_risk_events = (
    filtered_df["event_type"] == "high_risk"
).sum() if "event_type" in filtered_df.columns else 0

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Events", total_events)
col2.metric("Blinks", int(blink_events))
col3.metric("Yawns", int(yawn_events))
col4.metric("Drowsy Alerts", int(drowsy_events))
col5.metric("High Risk", int(high_risk_events))

st.divider()

# Fatigue score trend
if "timestamp" in filtered_df.columns and "fatigue_score" in filtered_df.columns:
    trend_df = filtered_df.dropna(subset=["timestamp"]).sort_values("timestamp")

    st.subheader("Fatigue Score Trend")
    if not trend_df.empty:
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(trend_df["timestamp"], trend_df["fatigue_score"])
        ax.set_xlabel("Time")
        ax.set_ylabel("Fatigue Score")
        ax.set_title("Fatigue Score Over Time")
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
    else:
        st.info("Not enough timestamped data for fatigue trend.")

# Event distribution
if "event_type" in filtered_df.columns:
    st.subheader("Event Distribution")
    event_counts = filtered_df["event_type"].value_counts()

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(event_counts.index, event_counts.values)
    ax.set_xlabel("Event Type")
    ax.set_ylabel("Count")
    ax.set_title("Distribution of Logged Events")
    plt.xticks(rotation=30)
    plt.tight_layout()
    st.pyplot(fig)

st.divider()

# Average metrics
st.subheader("Average Metrics")

metric_cols = []
for col in ["ear", "mar", "fatigue_score", "yaw_angle"]:
    if col in filtered_df.columns:
        metric_cols.append(col)

if metric_cols:
    avg_data = filtered_df[metric_cols].mean(numeric_only=True).round(3)
    st.dataframe(avg_data.to_frame(name="Average"), use_container_width=True)
else:
    st.info("No numeric metrics available.")

st.divider()

# Recent events
st.subheader("Recent Events")
display_df = filtered_df.copy()

if "timestamp" in display_df.columns:
    display_df = display_df.sort_values("timestamp", ascending=False)

st.dataframe(display_df.head(50), use_container_width=True)

# Download option
st.download_button(
    label="Download filtered CSV",
    data=filtered_df.to_csv(index=False),
    file_name="filtered_driver_drowsiness_events.csv",
    mime="text/csv",
)