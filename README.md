<div align="center">

# AMR Fleet Orchestration Platform

### A production-grade, real-time warehouse brain for autonomous mobile robot fleets — live telemetry, TOPSIS multi-criteria dispatch, WebSocket streaming, and a React operational command center, all wired together in a containerized microservice stack.

<br/>

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-Streams-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)

<br/>

<!-- Drag your .mp4 into this README on the GitHub web editor to embed the demo -->
<!-- https://github.com/Niyati001/AMR-Orchestration-Platform/assets/... -->

</div>

---

## The Problem This Solves

Most robot dispatch systems assign the nearest available robot. That's a greedy heuristic — and it fails under real warehouse conditions.

Battery is draining. Zones are getting congested. Some robots are mid-task. Some have degraded health scores. Nearest-robot logic ignores all of it and consistently makes locally optimal, globally poor assignments.

This system solves that with a three-layer real-time pipeline:

1. **Ingest fleet state** — 20 robots stream live telemetry (position, battery, speed, health, obstacles) through a Redis Streams pipeline into PostgreSQL
2. **Score every candidate** — when a task arrives, TOPSIS ranks all eligible robots across 7 weighted criteria simultaneously — not just distance
3. **Dispatch and stream** — the optimal robot is selected, the full ranking is published to Redis, and the React dashboard updates live over WebSocket

---

## Platform at a Glance

<div align="center">

| Metric | Value |
|:---|:---:|
| Dispatch algorithm | TOPSIS (7-criteria MCDM) |
| **Criteria evaluated per dispatch** | **7** |
| Fleet size (simulator) | 20 robots |
| Microservices | 5 independent FastAPI services |
| Streaming layer | Redis Streams with consumer groups |
| **WebSocket latency (typical)** | **< 50 ms** |
| Frontend | React 18 · TypeScript · Tailwind · Recharts |
| Deployment | Docker Compose · Nginx · Static build |

</div>

---

## System Architecture

```
             ┌────────────────────────────────────────┐
             │              SIMULATOR                 │
             │  20 robots · position · battery ·      │
             │  speed · health · obstacle detection   │
             └───────────────────┬────────────────────┘
                                 │  HTTP POST /telemetry
             ┌───────────────────▼────────────────────┐
             │          TELEMETRY SERVICE             │
             │  FastAPI · PostgreSQL persistence      │
             │  Publishes → telemetry_stream          │
             │               alert_stream             │
             └──────────────────┬─────────────────────┘
                                │
              ┌─────────────────▼──────────────────┐
              │           REDIS STREAMS            │◄── task_stream (inbound tasks)
              │       Consumer Group Routing       │
              │   telemetry_stream · alert_stream  │
              │         dispatch_stream            │
              └──────┬──────────────┬──────────────┘
                     │              │
        ┌────────────▼───┐  ┌───────▼────────────────────────────┐
        │   WEBSOCKET    │  │         DISPATCH SERVICE           │
        │    GATEWAY     │  │  FastAPI · Consumes task_stream    │
        │   FastAPI      │  │                                    │
        │   Fan-out to   │  │  ┌─────────────────────────────┐  │
        │   browsers     │  │  │       TOPSIS ENGINE         │  │
        └────────┬───────┘  │  │  Normalize → Weight →       │  │
                 │          │  │  Ideal best / worst →       │  │
                 │          │  │  Euclidean distances →      │  │
                 │          │  │  Relative closeness score   │  │
                 │          │  └─────────────────────────────┘  │
                 │          │  Publishes → dispatch_stream      │
                 │          └────────────────────────────────────┘
                 │
        ┌────────▼──────────────────────────────────────────┐
        │                 REACT DASHBOARD                   │
        │  Fleet Map · Battery Charts · Dispatch Log        │
        │  Alert Panel · Fleet Stats · Robot List           │
        │  Live WebSocket · Tailwind CSS · Recharts         │
        └────────────────────────┬──────────────────────────┘
                                 │
                        ┌────────▼────────┐
                        │      NGINX      │  ← single public entry point
                        │    Port 80      │    API · WebSocket · Static files
                        └─────────────────┘
```

---

## How TOPSIS Dispatch Works

When a task arrives, every eligible robot (status `IDLE` or `ACTIVE`, battery > 20%) is scored across 7 criteria simultaneously:

<div align="center">

| # | Criterion | Type | Weight | Rationale |
|:---:|:---|:---:|:---:|:---|
| 1 | Battery level | Benefit | 0.20 | Avoid depleting robots mid-task |
| 2 | Distance to pickup | Cost | **0.25** | Primary efficiency driver |
| 3 | Zone congestion | Cost | 0.15 | Avoid routing into crowded zones |
| 4 | Current workload | Cost | 0.15 | Don't overload robots already on a task |
| 5 | Estimated delay | Cost | 0.10 | Time-to-pickup proxy (distance / speed) |
| 6 | Health score | Benefit | 0.10 | Prefer mechanically sound robots |
| 7 | Priority compatibility | Benefit | 0.05 | Task-type fit |

</div>

The algorithm, step by step:

1. **Vector normalise** the decision matrix across all candidates
2. **Apply weights** to produce the weighted normalised matrix
3. Identify the **Ideal Best** (max of benefit criteria, min of cost criteria) and **Ideal Worst**
4. Compute **Euclidean distance** of each robot to both ideals
5. Rank by **relative closeness** = `D_worst / (D_best + D_worst)` — higher is better

The full ranking, not just the winner, is published to the dispatch stream and visible in the dashboard. No black boxes.

---

## Dashboard

### Fleet Command Center — Live Map + Status

<!-- Add screenshot: drag image into this file on the GitHub web editor -->

The primary view. Every robot is plotted in real time on the warehouse grid with status indicators, battery level, and active task ID. Fleet-wide stats (active, idle, charging, alerts) update on every telemetry tick.

---

### Battery Analytics

<!-- Add screenshot: drag image into this file on the GitHub web editor -->

Rolling battery history for all robots simultaneously. Sampled every 5 seconds. Useful for spotting robots approaching the dispatch-exclusion threshold (< 20%) before they drop off the eligible pool.

---

### Dispatch Log — Full TOPSIS Rankings

<!-- Add screenshot: drag image into this file on the GitHub web editor -->

Every dispatch decision logged with the chosen robot, its TOPSIS score, the full candidate ranking, and timestamp. The reasoning behind every assignment is visible — not just the outcome.

---

### Alert Panel

<!-- Add screenshot: drag image into this file on the GitHub web editor -->

Real-time alerts streamed from the telemetry service — obstacle detections, low battery warnings, health degradation events. Capped at 200 live events with automatic scroll.

---

## Services

| Service | Responsibility |
|:---|:---|
| `telemetry-service` | Ingest robot telemetry, persist to PostgreSQL, publish to Redis Streams |
| `dispatch-service` | Consume task stream, run TOPSIS ranking, publish dispatch decisions |
| `analytics-service` | Aggregate fleet performance metrics and trend data |
| `websocket-gateway` | Fan out Redis Streams events to all connected browser clients |
| `simulator` | Generate realistic robot traffic — 20 robots, configurable fleet size |

All services run on an isolated Docker network. Only Nginx is exposed on port 80.

---

## Tech Stack

```
Algorithm        TOPSIS (NumPy) — implemented from first principles, not a library call
Backend          FastAPI · Python 3.11 · asyncio · aioredis
Messaging        Redis Streams with consumer groups
Database         PostgreSQL 16 · SQLAlchemy (async) · asyncpg
Frontend         React 18 · TypeScript · Vite · Tailwind CSS · Recharts
Infrastructure   Docker Compose · Nginx reverse proxy · Static build
Showcase         Streamlit
```

---

## Quick Start

```bash
git clone https://github.com/Niyati001/AMR-Orchestration-Platform.git
cd AMR-Orchestration-Platform
cp .env.example .env
docker compose -f docker-compose.prod.yml up --build -d
```

Open `http://localhost` — the simulator starts generating robot traffic automatically.

**Local development (hot-reload):**

```bash
docker compose up --build
```

**Seed the dispatch queue with 300 tasks:**

```bash
python scripts/seed_tasks.py
```

---

## Streamlit Showcase

A lightweight public landing page (`streamlit_app.py`) can be deployed to Streamlit Cloud for recruiter-accessible project access without running the full Docker stack.

```
1. Connect this repo to Streamlit Cloud
2. Set app file → streamlit_app.py
3. Deploy and share the URL
```

---

## What This Demonstrates

- **Distributed systems design** — five independent services communicating through Redis Streams with no direct coupling between them
- **Applied algorithms** — TOPSIS implemented from first principles using NumPy; not a library call, not a heuristic
- **Real-time data pipeline** — telemetry → Redis consumer group → WebSocket fan-out → browser in under 50ms
- **Production infrastructure** — Nginx as the single public gateway, pre-built static frontend, private Docker network, environment-separated Compose files
- **Full-stack delivery** — PostgreSQL schema to React UI, deployed end-to-end in a single `docker compose up`

---

<div align="center">

*Production prototype. Designed to demonstrate real-time microservice architecture, multi-criteria decision analysis, and live operational dashboard engineering.*

</div>
