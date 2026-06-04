import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="AMR Fleet Orchestration Platform",
    page_icon="🤖",
    layout="wide",
)

st.title("AMR Fleet Orchestration Platform")
st.markdown(
    """
    **Public showcase for a real-time autonomous mobile robot orchestration platform.**
    This demo highlights the architecture, fleet telemetry, dispatch monitoring, and analytics used in a production-ready Docker Compose system.
    """
)

st.markdown("---")

col1, col2 = st.columns([2, 1])
with col1:
    st.subheader("What this project does")
    st.write(
        "This platform orchestrates an AMR fleet using a microservice architecture. "
        "It includes telemetry ingestion, dispatch scheduling, analytics processing, WebSocket streaming, and a live dashboard."
    )
    st.write(
        "The full platform is containerized and can run on any public cloud host that supports Docker Compose. "
        "This Streamlit app is a lightweight public landing page for the project."
    )

with col2:
    st.subheader("Built with")
    st.write("- React + Vite frontend")
    st.write("- FastAPI backend services")
    st.write("- PostgreSQL + Redis")
    st.write("- Docker Compose production deployment")
    st.write("- Streamlit public showcase")

st.markdown("---")

st.subheader("Live demo preview")
robot_count = 18
average_battery = 78
active_dispatches = 7
alert_count = 4

metrics = st.columns(4)
metrics[0].metric("Active robots", robot_count)
metrics[1].metric("Average battery", f"{average_battery}%")
metrics[2].metric("Active dispatches", active_dispatches)
metrics[3].metric("Current alerts", alert_count)

st.markdown("### Fleet state snapshot")

statuses = ["idle", "moving", "charging", "error"]
robots = [
    {
        "Robot ID": f"R-{i:03}",
        "Status": np.random.choice(statuses, p=[0.4, 0.35, 0.2, 0.05]),
        "Battery": np.random.randint(45, 100),
        "Task": np.random.choice(["delivery", "inspection", "pickup", "return", "idle"]),
        "Temperature": round(np.random.uniform(23.0, 30.0), 1),
    }
    for i in range(1, 13)
]

robot_df = pd.DataFrame(robots)
st.dataframe(robot_df, use_container_width=True)

st.markdown("### Architecture overview")
st.write(
    "The production deployment uses a reverse proxy and a Docker Compose stack with separate containers for telemetry, dispatch, analytics, WebSocket gateway, frontend, simulator, PostgreSQL, and Redis. "
    "This makes the system easy to run in a cloud environment with a stable public endpoint."
)

st.markdown("---")

st.subheader("Deploy this repo publicly")
st.write(
    "To expose the full platform publicly, you can deploy the Docker Compose production stack to a cloud host such as a Virtual Private Server, AWS EC2, DigitalOcean, or Render. "
    "This Streamlit app can be deployed separately on Streamlit Cloud to provide a public project showcase."
)

st.write("### Deployment steps")
st.write(
    "1. Connect this repository to Streamlit Cloud and set the app file to `streamlit_app.py`.\n"
    "2. Add `streamlit` to `requirements.txt` (already included).\n"
    "3. Deploy to make the project landing page available via a public Streamlit link."
)
