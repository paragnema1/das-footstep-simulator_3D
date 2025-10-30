import streamlit as st
import numpy as np
import plotly.graph_objects as go
import time

st.set_page_config(page_title="DAS Footstep Visualization", layout="wide")

st.title("🚆 Distributed Acoustic Sensing (DAS) – Footstep Simulation")
st.markdown("""
This 3D simulation shows how a Distributed Acoustic Sensing (DAS) system 
detects vibrations (like footsteps) near a railway track.  
When the person moves **away from the track**, the signal is calm.  
When they **approach**, vibration spikes appear — simulating footstep detection.
""")

# Sidebar controls
st.sidebar.header("Simulation Settings")
track_length = st.sidebar.slider("Track length (meters)", 50, 200, 100)
walk_speed = st.sidebar.slider("Person speed (m/s)", 0.5, 2.0, 1.0)
update_rate = st.sidebar.slider("Animation speed (seconds)", 0.05, 0.3, 0.1)
signal_strength = st.sidebar.slider("Max signal amplitude", 0.5, 2.0, 1.0)

# Spatial setup
x = np.linspace(0, track_length, 200)
fiber_y = np.zeros_like(x)
fiber_z = np.zeros_like(x)

# Display containers
viz = st.empty()

if st.button("▶️ Start Simulation"):
    st.info("Simulation running... (Press stop to restart)")
    person_pos = 0.0
    person_y = 10.0  # start far from track

    while person_pos < track_length:
        # --- Simulate person walking towards and then along the track ---
        if person_pos < track_length / 3:
            # Far away from track
            person_y = 10.0 - 0.3 * person_pos  # moving closer
        elif person_pos < 2 * track_length / 3:
            # Walking near track
            person_y = 0.5 + 0.2 * np.sin(person_pos / 3)
        else:
            # Moving away again
            person_y = (person_pos - 2 * track_length / 3) * 0.4 + 0.5

        # --- Compute vibration signal ---
        dist = np.abs(person_y)  # distance from track
        coupling = np.exp(-0.5 * (dist**2))  # less vibration if farther
        vibration = signal_strength * coupling * np.exp(-0.05 * (x - person_pos)**2) * np.sin(0.4 * x)

        # --- Create 3D Plot ---
        fig = go.Figure()

        # Track line
        fig.add_trace(go.Scatter3d(
            x=x, y=fiber_y, z=fiber_z,
            mode='lines', line=dict(color='gray', width=8),
            name='Rail Track'
        ))

        # Vibration waveform
        fig.add_trace(go.Scatter3d(
            x=x, y=np.zeros_like(x),
            z=vibration,
            mode='lines',
            line=dict(color='blue', width=5),
            name='DAS Signal'
        ))

        # Person marker
        fig.add_trace(go.Scatter3d(
            x=[person_pos], y=[person_y], z=[0],
            mode='markers',
            marker=dict(size=6, color='red'),
            name='Person'
        ))

        fig.update_layout(
            scene=dict(
                xaxis_title='Distance (m)',
                yaxis_title='Person offset (m)',
                zaxis_title='Signal amplitude',
                xaxis=dict(nticks=6, range=[0, track_length]),
                yaxis=dict(range=[-10, 10]),
                zaxis=dict(range=[-2, 2]),
            ),
            margin=dict(l=0, r=0, b=0, t=0),
            showlegend=False
        )

        viz.plotly_chart(fig, use_container_width=True)

        # Update position
        person_pos += walk_speed * update_rate * 5
        time.sleep(update_rate)

    st.success("✅ Simulation complete!")
else:
    st.info("Press ▶️ to start the simulation.")
