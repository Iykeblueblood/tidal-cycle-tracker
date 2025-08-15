# app.py (Final, Bypassing the Bug)

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

# --- Page Configuration ---
st.set_page_config(
    page_title="Tidal Cycle Tracker",
    page_icon="🌸",
    layout="wide"
)

# --- App Styling ---
st.markdown("""
<style>
    .stMetric {
        border-radius: 10px;
        padding: 20px;
        background-color: #f0f2f6;
    }
    .stMetric > div:nth-child(2) {
        font-size: 2rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


# --- Sidebar for User Inputs ---
with st.sidebar:
    st.title("🌸 Tidal")
    st.header("Your Cycle Details")
    st.write("Please provide your cycle information to get a personalized forecast.")

    last_period_start = st.date_input(
        "First Day of Your Last Period",
        datetime.now().date() - timedelta(days=20),
        help="Select the date when your last menstrual period began."
    )

    cycle_length = st.slider(
        "Average Cycle Length (days)",
        min_value=20, max_value=45, value=28,
        help="The number of days from the start of one period to the start of the next."
    )

    period_duration = st.slider(
        "Average Period Duration (days)",
        min_value=2, max_value=10, value=5,
        help="The typical number of days your period lasts."
    )

# --- Main Page Content ---
st.title("Your Personal Cycle Companion")
st.markdown("Tidal helps you understand your menstrual cycle, predicting your next period, fertile window, and ovulation day.")
st.divider()

# --- Core Calculations (Rule-Based Logic) ---
next_period_start = last_period_start + timedelta(days=cycle_length)
next_period_end = next_period_start + timedelta(days=period_duration)
ovulation_day = next_period_start - timedelta(days=14)
fertile_window_start = ovulation_day - timedelta(days=5)
fertile_window_end = ovulation_day

today = datetime.now().date()
days_to_next_period = (next_period_start - today).days

# --- Display Key Predictions in Attractive Metrics ---
st.header("🔮 Your Upcoming Cycle Forecast")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="🩸 Next Estimated Period", value=next_period_start.strftime("%B %d, %Y"), delta=f"{days_to_next_period} days from now" if days_to_next_period >= 0 else "Cycle Overdue")
with col2:
    st.metric(label="🥚 Estimated Ovulation Day", value=ovulation_day.strftime("%B %d, %Y"), delta="Peak Fertility")
with col3:
    st.metric(label="🌿 Fertile Window", value=f"{fertile_window_start.strftime('%b %d')} - {fertile_window_end.strftime('%b %d')}", delta="High chance of conception")

st.divider()

# --- Visual Cycle Timeline ---
st.header("🗓️ Your Cycle Timeline")

# Use pandas Timestamps for plotting consistency
cycle_data = [
    {"Phase": "Last Period", "Start": pd.to_datetime(last_period_start), "End": pd.to_datetime(last_period_start + timedelta(days=period_duration))},
    {"Phase": "Follicular Phase", "Start": pd.to_datetime(last_period_start), "End": pd.to_datetime(ovulation_day)},
    {"Phase": "Fertile Window", "Start": pd.to_datetime(fertile_window_start), "End": pd.to_datetime(fertile_window_end + timedelta(days=1))},
    {"Phase": "Ovulation", "Start": pd.to_datetime(ovulation_day), "End": pd.to_datetime(ovulation_day + timedelta(days=1))},
    {"Phase": "Luteal Phase", "Start": pd.to_datetime(ovulation_day), "End": pd.to_datetime(next_period_start)},
    {"Phase": "Next Period", "Start": pd.to_datetime(next_period_start), "End": pd.to_datetime(next_period_end)},
]
df_cycle = pd.DataFrame(cycle_data)

color_map = {
    "Last Period": "Crimson", "Follicular Phase": "LightSkyBlue",
    "Fertile Window": "MediumSeaGreen", "Ovulation": "Gold",
    "Luteal Phase": "Plum", "Next Period": "Crimson"
}

fig = px.timeline(
    df_cycle,
    x_start="Start", x_end="End", y="Phase",
    color="Phase", color_discrete_map=color_map,
    title="Visual Representation of Your Current and Next Cycle"
)


# --- THE FINAL, ROBUST FIX: Use fig.add_shape() to bypass the buggy vline function ---
fig.add_shape(
    type="line",
    x0=pd.to_datetime(today),
    x1=pd.to_datetime(today),
    y0=0,
    y1=1,
    yref="paper", # This makes the line span the full height of the plot
    line=dict(color="Black", width=3, dash="dash")
)
# Add a separate annotation for the line
fig.add_annotation(
    x=pd.to_datetime(today),
    y=0.95, # Position the text near the top
    yref="paper",
    text="Today",
    showarrow=False,
    yshift=10
)
# --- END OF FIX ---


fig.update_yaxes(autorange="reversed")
fig.update_layout(showlegend=False)
st.plotly_chart(fig, use_container_width=True)

# --- Current Status & Health Tip ---
st.header("✨ Your Status Today")
day_of_cycle = (today - last_period_start).days + 1

if day_of_cycle < 0:
    current_phase = "Before your last cycle started."
    tip = "Getting ready for a new cycle!"
elif last_period_start <= today < (last_period_start + timedelta(days=period_duration)):
    current_phase = "Menstrual Phase"
    tip = f"You're on day {day_of_cycle} of your period. Remember to stay hydrated and rest if you need to. Iron-rich foods can be helpful."
elif fertile_window_start <= today <= fertile_window_end:
    current_phase = "Fertile Window"
    tip = "You are currently in your most fertile phase. This is the optimal time for conception."
elif today == ovulation_day:
    current_phase = "Ovulation Day"
    tip = "Peak fertility today! Your body is releasing an egg."
else:
    current_phase = "Luteal Phase"
    tip = "Your body is preparing for the next period. You might experience PMS symptoms. Self-care is key!"
    
st.info(f"**You are currently on Day {day_of_cycle} of your cycle: {current_phase}**\n\n*Health Tip: {tip}*")

# --- Disclaimer ---
st.warning(
    "**Disclaimer:** Tidal is a predictive tool based on calendar-based calculations and should not be used as a form of contraception or for medical diagnosis. "
    "Cycle lengths can vary. Please consult a healthcare professional for medical advice."
)