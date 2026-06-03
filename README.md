# AMR Fleet Orchestration Platform

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-Streams-DC382D?logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)

Real-time autonomous mobile robot (AMR) fleet orchestration using **TOPSIS multi-criteria decision analysis** for optimal task dispatch. A containerized microservice system with live telemetry, WebSocket streaming, and a React operational dashboard.

---

## Demo

<!-- Upload your .mp4 to this README via the GitHub web editor (drag into the edit box) and paste the generated URL below -->
<!-- https://github.com/Niyati001/AMR-Orchestration-Platform/assets/... -->

---

## Architecture

```mermaid
graph TD
    SIM[Simulator<br/>robot traffic generator] -->|HTTP POST| TEL

    subgraph Services
        TEL[Telemetry Service<br/>FastAPI]
        DIS[Dispatch Service<br/>FastAPI + TOPSIS]
        ANA[Analytics Service<br/>FastAPI]
        WS[WebSocket Gateway<br/>FastAPI]
    end

    TEL -->|telemetry_stream| REDIS[(Redis Streams)]
    DIS -->|dispatch_stream| REDIS
    TEL -->|alert_stream| REDIS
    REDIS --> WS
    REDIS --> DIS
    TEL <--> PG[(PostgreSQL)]

    WS -->|WebSocket /ws| NGINX
    TEL -->|/api/telemetry| NGINX
    DIS -->|/api/dispatch| NGINX
    ANA -->|/api/analytics| NGINX

    NGINX[Nginx<br/>reverse proxy] --> FE[React Dashboard<br/>Vite + Tailwind]

    style REDIS fill:#DC382D,color:#fff
    style PG fill:#4169E1,color:#fff
    style NGINX fill:#009639,color:#fff
    style FE fill:#61DAFB,color:#000
```

---

## How the TOPSIS dispatch engine works

When a task arrives, the dispatch service scores every eligible robot across **7 criteria** using the TOPSIS (Technique for Order Preference by Similarity to Ideal Solution) algorithm:

| Criterion | Type | Weight |
|-----------|------|--------|
| Battery level | Benefit | 0.20 |
| Distance to pickup | Cost | 0.25 |
| Zone congestion | Cost | 0.15 |
| Current workload | Cost | 0.15 |
| Estimated delay | Cost | 0.10 |
| Health score | Benefit | 0.10 |
| Priority compatibility | Benefit | 0.05 |

Each robot is vector-normalized and projected onto a weighted decision matrix. The algorithm computes Euclidean distance to the ideal best and ideal worst solutions, then ranks robots by relative closeness score. The top-ranked robot is dispatched and the full ranking is published to Redis Streams for dashboard visibility.

---

## Tech stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| Backend | FastAPI, Python 3.11, asyncio |
| Algorithm | TOPSIS (NumPy) |
| Messaging | Redis Streams with consumer groups |
| Database | PostgreSQL 16, SQLAlchemy (async) |
| Infrastructure | Docker Compose, Nginx reverse proxy |
| Showcase | Streamlit |

---

## Services

| Service | Port (internal) | Responsibility |
|---------|----------------|----------------|
| `telemetry-service` | 8001 | Ingest robot telemetry, persist to PostgreSQL, publish to Redis |
| `dispatch-service` | 8002 | Consume task stream, run TOPSIS, publish dispatch decisions |
| `analytics-service` | 8003 | Fleet performance metrics and trend aggregation |
| `websocket-gateway` | 8004 | Fan-out Redis Streams to connected browser clients |
| `simulator` | — | Generate realistic robot telemetry for demos and load testing |
| `frontend` | — | React dashboard — map, battery chart, alerts, dispatch log |
| `nginx` | 80 | Reverse proxy, API routing, WebSocket proxy, static file hosting |

---

## Quick start

```bash
git clone https://github.com/Niyati001/AMR-Orchestration-Platform.git
cd amr-orchestration-platform
cp .env.example .env
docker compose -f docker-compose.prod.yml up --build -d
```

Open `http://localhost` — the dashboard connects live once the simulator starts generating telemetry.

For local development with hot-reload:

```bash
docker compose up --build
```

---

## Streamlit showcase

A lightweight public landing page (`streamlit_app.py`) can be deployed to Streamlit Cloud for recruiter-friendly project access without spinning up the full stack.

1. Connect this repo to [Streamlit Cloud](https://streamlit.io/cloud)
2. Set the app file to `streamlit_app.py`
3. Deploy and share the generated URL

---

## What this demonstrates

- **Distributed systems design**: five independent services communicating through Redis Streams with no direct coupling
- **Real-time data pipeline**: telemetry → Redis → WebSocket → browser with sub-second latency
- **Applied algorithms**: TOPSIS implemented from first principles using NumPy, not a library call
- **Production infrastructure**: Nginx as gateway, pre-built static frontend, private Docker network, environment-separated Compose files
- **Full-stack delivery**: from PostgreSQL schema to React UI, deployed end-to-end in a single `docker compose up`
