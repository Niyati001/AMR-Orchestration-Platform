<div align="center">

# AMR Fleet Orchestration Platform

### *A production-grade warehouse brain for autonomous robot fleets — real-time telemetry, TOPSIS multi-criteria dispatch, Redis event streaming, and a live React command center, containerized end-to-end.*

<br/>

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React_18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://typescriptlang.org)
[![Redis](https://img.shields.io/badge/Redis_Streams-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL_16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgresql.org)
[![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docs.docker.com/compose)
[![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)](https://numpy.org)

<br/>

</div>

---

## TL;DR

- Built a **production microservices platform** that orchestrates a fleet of 20 autonomous warehouse robots in real time
- Implemented **TOPSIS** (Technique for Order Preference by Similarity to Ideal Solution) from first principles using NumPy — evaluating 7 criteria simultaneously per dispatch decision
- Designed a **Redis Streams pipeline** that carries telemetry, alerts, and dispatch decisions from robots to the React dashboard in under 50 ms
- 5 independent FastAPI services + simulator + Nginx reverse proxy, all containerized in a single `docker compose up`
- **No heuristics. No black boxes.** Every dispatch decision is ranked, scored, and fully explainable

---

## The Problem With "Just Pick the Nearest Robot"

Most automated dispatch systems use a greedy rule: assign the closest available robot. Simple. Fast. Wrong.

Picture this in a live warehouse:

> Task arrives. **R03** is 8 units away. **R11** is 14 units away.  
> Nearest-robot logic assigns **R03** — but R03's battery is at 12%, it's already on another task, and 9 other robots are crowding its zone.  
> **R11** is idle, fully charged, and in an open corridor.  

Nearest-robot just made a decision that will strand R03 mid-task with a dead battery, block the zone, and queue a recovery sequence. Multiply this across 50 tasks/hour and your warehouse throughput collapses.

This platform solves that by running a **multi-criteria decision analysis** on every eligible robot, every time.

---

## Platform at a Glance

<div align="center">

| Dimension | Value |
|:---|:---|
| Dispatch algorithm | TOPSIS — 7-criteria MCDM, implemented from first principles |
| Criteria evaluated per dispatch | Battery · Distance · Congestion · Workload · Delay · Health · Priority |
| Fleet size (simulated) | 20 autonomous robots |
| Microservices | 5 independent FastAPI services |
| Message bus | Redis Streams with Consumer Groups |
| WebSocket latency | < 50 ms telemetry-to-dashboard |
| Frontend | React 18 · TypeScript · Tailwind CSS · Recharts |
| Database | PostgreSQL 16 with time-series indexes |
| Infrastructure | Docker Compose · Nginx reverse proxy · Multi-stage builds |

</div>

---

## System Architecture

```
╔══════════════════════════════════════════════════════════════════╗
║                        SIMULATOR                                 ║
║   20 async Python coroutines — each is an independent robot     ║
║   Battery drain · Position tracking · Health degradation        ║
║   Obstacle detection · Auto-charging · Random failure (0.1%)    ║
╚══════════════════════════════╦═══════════════════════════════════╝
                               │  POST /telemetry (every 1–2s)
╔══════════════════════════════▼═══════════════════════════════════╗
║                    TELEMETRY SERVICE  :8001                      ║
║   Validates + persists to PostgreSQL (upsert + time-series log) ║
║   Publishes to Redis:                                            ║
║     robots:latest  ← hash map for instant state reads           ║
║     telemetry_stream · alert_stream                              ║
╚════════════════╦═════════════════════════════════════════════════╝
                 │
╔════════════════▼══════════════════════════════════════════════╗
║                        REDIS  :6379                           ║
║   ┌─────────────────────────────────────────────────────┐    ║
║   │  Hash   robots:latest   → robot state (µs access)   │    ║
║   ├─────────────────────────────────────────────────────┤    ║
║   │  Stream telemetry_stream → WebSocket Gateway        │    ║
║   │  Stream alert_stream     → WebSocket Gateway        │    ║
║   │  Stream dispatch_stream  → WebSocket Gateway        │    ║
║   │  Stream task_stream      → Dispatch Service         │    ║
║   └─────────────────────────────────────────────────────┘    ║
╚══╦════════════════════════════════╦═════════════════════════╝
   │                                │
╔══▼═══════════════════╗   ╔════════▼═════════════════════════════╗
║  WEBSOCKET GATEWAY   ║   ║      DISPATCH SERVICE  :8002         ║
║  :8004               ║   ║                                      ║
║                      ║   ║  Consumer Group: dispatch_cg         ║
║  Fans out all 3      ║   ║  Reads task_stream, fetches          ║
║  Redis streams to    ║   ║  robots:latest, runs TOPSIS:         ║
║  every connected     ║   ║                                      ║
║  browser client      ║   ║  ┌────────────────────────────┐      ║
║  over WebSocket      ║   ║  │  1. Build 14×7 matrix      │      ║
║                      ║   ║  │  2. Vector normalise       │      ║
║  Auto-reconnect on   ║   ║  │  3. Apply weights          │      ║
║  drop                ║   ║  │  4. Ideal best / worst     │      ║
╚══════════╦═══════════╝   ║  │  5. Euclidean distances    │      ║
           │               ║  │  6. Score = D⁻/(D⁺+D⁻)   │      ║
           │               ║  └────────────────────────────┘      ║
           │               ║  Publishes winner + full ranking      ║
           │               ╚══════════════════════════════════════╝
           │
╔══════════▼════════════════════════════════════════════════════╗
║                      REACT DASHBOARD                          ║
║  Warehouse Map · Fleet Stats · Battery Chart                  ║
║  Alert Panel · Robot List · TOPSIS Dispatch Log               ║
╚═══════════════════════╦═══════════════════════════════════════╝
                        │
               ╔════════▼═════════╗
               ║      NGINX       ║  ← single public entry point
               ║    Port 80       ║    /api/* · /ws · static files
               ╚══════════════════╝
```

---

## Visual Walkthrough

### Executive Dashboard

A real-time command center for monitoring fleet health, dispatch activity, battery performance, alerts, and robot utilization across the warehouse.

![Executive Dashboard](assets/dashboard.png)

---

### Warehouse Floor Monitoring

Interactive warehouse map displaying robot positions, operational states, congestion patterns, and fleet distribution in real time.

![Warehouse Floor Monitoring](assets/warehouse_map.png)

---

### Fleet Health & Status Monitoring

Live robot-level telemetry including operational status, battery percentage, temperature, and active task assignment.

![Robot Fleet Monitoring](assets/robot_fleet.png)

---

### Battery Analytics

Streaming battery telemetry visualized in real time, enabling proactive charging decisions and fleet health monitoring.

![Battery Trends](assets/battery_trends.png)

---

### Alert Management System

Centralized event monitoring for robot faults, high temperatures, low battery conditions, blocked paths, and operational anomalies.

![Alert Management](assets/alerts_panel.png)

---

### Explainable TOPSIS Dispatch Decisions

Every dispatch assignment is logged with its computed TOPSIS score, ensuring complete transparency and auditability of task allocation decisions.

![TOPSIS Dispatch Log](assets/topsis_dispatch.png)

---

## TOPSIS — The Dispatch Brain

### Why not just use ML?

TOPSIS is **fully explainable** — every dispatch decision comes with a ranked list of all candidates and the exact score each one received. In logistics, you can't have a black box making fleet decisions. When a robot breaks down mid-task, you need to know *why* it was chosen. TOPSIS gives you that audit trail instantly.

### The 7 Criteria

<div align="center">

| # | Criterion | Type | Weight | Why It Matters |
|:---:|:---|:---:|:---:|:---|
| 1 | **Battery level** | Benefit ↑ | 20% | A robot dispatched at 15% battery won't finish the task |
| 2 | **Distance to pickup** | Cost ↓ | **25%** | The primary efficiency driver — minimise time-to-task |
| 3 | **Zone congestion** | Cost ↓ | 15% | Routing into packed zones creates deadlocks |
| 4 | **Current workload** | Cost ↓ | 15% | Overloading already-active robots degrades throughput |
| 5 | **Estimated delay** | Cost ↓ | 10% | Distance ÷ speed — accounts for slow or damaged robots |
| 6 | **Health score** | Benefit ↑ | 10% | Prefer mechanically sound robots; degraded ones fail |
| 7 | **Priority compatibility** | Benefit ↑ | 5% | Match task urgency to robot suitability |

</div>

### The Algorithm (5 Steps)

```
Given N eligible robots and 7 criteria:

Step 1 — Normalise
  For each column j:  r_ij = x_ij / √(Σ x_ij²)
  Removes unit differences — battery % and grid distances become comparable.

Step 2 — Weight
  v_ij = w_j × r_ij
  Multiply each column by its weight vector [0.20, 0.25, 0.15, 0.15, 0.10, 0.10, 0.05]

Step 3 — Ideal Solutions
  A⁺ (ideal best) = { max v_ij if benefit, min v_ij if cost }  for each j
  A⁻ (ideal worst) = { min v_ij if benefit, max v_ij if cost }  for each j

Step 4 — Euclidean Distances
  D⁺_i = √( Σ (v_ij - A⁺_j)² )   ← distance from ideal best
  D⁻_i = √( Σ (v_ij - A⁻_j)² )   ← distance from ideal worst

Step 5 — Relative Closeness (0 → 1, higher is better)
  Score_i = D⁻_i / (D⁺_i + D⁻_i)

  Robot with highest Score wins the task.
```

### A Real Dispatch, Traced

```
Task T464783 arrives — pickup at (45.2, 12.8), priority 3

14 eligible robots identified (IDLE/ACTIVE, battery > 20%)

TOPSIS runs on a 14×7 matrix in ~0.3ms (NumPy vectorised)

Top 5 ranking:
  1. R07  score: 0.7842  ← winner  [ battery:73%, dist:6.1, congestion:0.12 ]
  2. R14  score: 0.6931              [ battery:81%, dist:9.3, congestion:0.08 ]
  3. R02  score: 0.5714              [ battery:44%, dist:5.9, congestion:0.41 ]
  4. R19  score: 0.4203              [ battery:88%, dist:18.2, congestion:0.09 ]
  5. R11  score: 0.3891              [ battery:22%, dist:7.1, congestion:0.18 ]

Note: R02 is closer than R07 (5.9 vs 6.1 units) but its zone congestion
      of 0.41 pulls its score down. Nearest-robot logic would have picked R02.

Decision published to dispatch_stream → WebSocket Gateway → browser in <50ms
```

---

## Data Pipeline — From Sensor to Screen

```
Robot hardware / simulator
        │
        │  POST /telemetry  (HTTP, every 1–2 seconds)
        ▼
Telemetry Service
        │
        ├──► PostgreSQL  (robots table upsert + telemetry_logs insert)
        │
        ├──► Redis HSET  robots:latest[R07] = "{battery:73.1, ...}"
        │    (microsecond reads — Dispatch Service never queries Postgres for state)
        │
        └──► Redis XADD  telemetry_stream
                         alert_stream  (if battery<15% / temp>65°C / ERROR)
                              │
                    WebSocket Gateway
                    (streams to all connected browsers)
                              │
                    React Dashboard
                    (state update via useFleetWebSocket hook)
                              │
                    User sees live robot position on warehouse map

Parallel path for tasks:

Client (seed_tasks.py)
        │
        │  POST /tasks
        ▼
Dispatch Service API ──► Redis XADD task_stream  (returns "queued" immediately)

Background consumer loop
        │
        ├── XREADGROUP task_stream (Consumer Group: dispatch_cg)
        ├── HGETALL robots:latest  (single Redis call for all robot state)
        ├── run_topsis(candidates)
        ├── XADD dispatch_stream  (winner + full ranking)
        ├── INSERT dispatch_decisions (PostgreSQL audit log)
        └── XACK  (prevents double-processing if service crashes mid-task)
```

---

## Services

<div align="center">

| Service | Port | Role |
|:---|:---:|:---|
| `simulator` | — | 20 async Python coroutines simulating robot lifecycle — battery drain, movement, failures, auto-charging |
| `telemetry-service` | 8001 | Ingest telemetry, persist to PostgreSQL, publish to Redis Streams, generate alerts |
| `dispatch-service` | 8002 | Consume task stream via Consumer Group, run TOPSIS, publish dispatch decisions |
| `analytics-service` | 8003 | Fleet summary, congestion heatmap, dispatch statistics, telemetry rate |
| `websocket-gateway` | 8004 | Fan out Redis Streams → all connected WebSocket browser clients |
| `frontend` | — | React 18 dashboard built with Vite, served by Nginx |
| `nginx` | **80** | Reverse proxy — single public entry point for API, WebSocket, and static files |

</div>

---

## Dashboard

### Warehouse Map
Every robot rendered in real time on the warehouse grid. Color-coded by status. Battery percentage and task ID on hover.

```
  Status colors:
  ● IDLE      — green     (available for dispatch)
  ● ACTIVE    — blue      (currently on a task)
  ● CHARGING  — yellow    (at a charging station)
  ● ERROR     — red       (mechanical fault, excluded from dispatch)
  ● BLOCKED   — orange    (obstacle detected, 60% chance clear next tick)
```

### TOPSIS Dispatch Log
Every dispatch decision shown in full: task ID, chosen robot, TOPSIS score, and full candidate ranking. The reasoning behind every assignment is visible — not just the outcome.

### Battery Analytics
Rolling chart of fleet-average battery across the last 50 telemetry ticks. Spots robots approaching the 20% dispatch-exclusion threshold before they drop off the eligible pool.

### Alert Panel
Live-streamed alerts from the telemetry service — low battery, high temperature, robot errors, obstacle detections. Capped at 200 events with automatic scroll.

---

## Tech Stack

<div align="center">

| Layer | Technology | Why |
|:---|:---|:---|
| Algorithm | **NumPy (TOPSIS from scratch)** | Matrix ops in µs; full explainability — not a library call |
| Backend | **FastAPI + asyncio** | Async-first, auto-generates `/docs`, fastest Python web framework |
| Robot simulation | **asyncio + aiohttp** | 20 parallel coroutines — lighter and faster than threading |
| Message bus | **Redis Streams + Consumer Groups** | Built-in at-least-once delivery, exactly-once via XACK, µs latency |
| State cache | **Redis Hash (robots:latest)** | Dispatch reads full fleet state in a single HGETALL — no DB query |
| Database | **PostgreSQL 16 + asyncpg** | Time-series telemetry logs with composite index on `(robot_id, timestamp DESC)` |
| ORM | **SQLAlchemy (async)** | Async queries without blocking the event loop |
| Frontend | **React 18 + TypeScript + Vite** | Compile-time safety, hot reload, component isolation |
| Styling | **Tailwind CSS** | Zero custom CSS — utility classes directly in JSX |
| Charts | **Recharts** | React-native, responsive, composable |
| Gateway | **Nginx** | Reverse proxy + WebSocket upgrade headers + static file serving |
| Containers | **Docker Compose** | One-command full-stack launch; no "works on my machine" |

</div>

---

## Simulation Model

Each robot is an independent `async` Python coroutine running an update loop every 1–2 seconds. The model captures:

```
Lifecycle of a simulated robot:

IDLE  ──8% chance──►  ACTIVE (assigned target, starts moving)
         │
         ▼
   Battery drains 0.05–0.15% / tick (ACTIVE)
   Temperature rises slowly
   2% chance per tick: obstacle → BLOCKED
     └── 60% chance next tick: auto-clears → ACTIVE
   0.1% chance: hardware failure → ERROR
     └── 5% chance per tick: recovers → IDLE (health_score permanently drops)

ACTIVE ──► reaches target ──► IDLE

IDLE / ACTIVE ──► battery ≤ 15% ──► CHARGING
CHARGING ──► battery ≥ 95% ──► IDLE  (+0.5–1.5% / tick)
```

This means dispatch decisions at any given moment face a realistically messy fleet: robots mid-task, partially charged, recovering from faults, blocked in corridors. No clean test conditions.

---

## Engineering Decisions

**Redis vs Kafka**  
Redis Streams provides at-least-once delivery with Consumer Groups (identical to Kafka for this scale), microsecond latency, and was already in the stack for caching. Kafka would add a 3-broker cluster for no gain at 20 robots and 300 tasks.

**TOPSIS vs ML**  
TOPSIS produces a fully auditable decision on every dispatch call. The full ranking — every robot, every score — is published to the dispatch stream. An ML model would require training data (which doesn't exist yet), a feature store, retraining pipelines, and would still give you a number you can't explain. TOPSIS is the right tool when interpretability is non-negotiable.

**Consumer Groups for dispatch**  
The dispatch service uses `XREADGROUP` + `XACK`. If the service crashes between reading a task and publishing the decision, the task stays in the pending-entry list and will be reprocessed on restart. No tasks silently dropped.

**`"$"` position in WebSocket Gateway**  
The gateway subscribes from `"$"` (current position) on startup, not `"0"` (replay all history). A new browser connection doesn't need to replay 5,000 historical events — it needs the live state. Analytics service handles historical queries separately.

---

## Repository Structure

```
amr-orchestration-platform/
│
├── simulator/
│   ├── robot.py            ← Robot class: state machine, battery, movement, failures
│   ├── main.py             ← 20 robots spawned as async coroutines
│   └── config.py           ← NUM_ROBOTS, warehouse dimensions
│
├── services/
│   ├── telemetry-service/
│   │   ├── routes/telemetry.py  ← POST /telemetry handler
│   │   ├── routes/robots.py     ← GET /robots
│   │   ├── models.py            ← SQLAlchemy ORM
│   │   ├── schemas.py           ← Pydantic validation
│   │   └── redis_client.py      ← publish_telemetry / publish_alert
│   │
│   ├── dispatch-service/
│   │   ├── topsis.py       ← Pure TOPSIS: normalise → weight → rank (NumPy)
│   │   ├── dispatcher.py   ← Consumer loop + dispatch_task()
│   │   └── main.py         ← FastAPI + background consumer startup
│   │
│   ├── websocket-gateway/
│   │   └── main.py         ← WebSocket endpoint + Redis stream fan-out
│   │
│   └── analytics-service/
│       └── main.py         ← Fleet summary, congestion grid, dispatch stats
│
├── frontend/src/
│   ├── hooks/useFleetWebSocket.ts   ← WS connection + auto-reconnect
│   ├── components/
│   │   ├── WarehouseMap.tsx         ← Real-time robot grid
│   │   ├── FleetStats.tsx           ← Header metrics bar
│   │   ├── BatteryChart.tsx         ← Recharts rolling battery history
│   │   ├── AlertPanel.tsx           ← Streaming alerts list
│   │   ├── RobotList.tsx            ← Full robot state table
│   │   └── DispatchLog.tsx          ← TOPSIS decisions log
│   └── App.tsx                      ← State management, WebSocket wiring
│
├── infrastructure/
│   ├── nginx/nginx.conf    ← Reverse proxy + WebSocket upgrade config
│   └── postgres/init.sql   ← Schema + composite indexes
│
├── scripts/
│   └── seed_tasks.py       ← POST 50–300 tasks to the dispatch queue
│
├── docker-compose.yml      ← Development (hot-reload)
└── docker-compose.prod.yml ← Production (pre-built static frontend)
```

---

## Quick Start

```bash
# Clone
git clone https://github.com/Niyati001/AMR-Orchestration-Platform.git
cd AMR-Orchestration-Platform

# Configure
cp .env.example .env

# Launch everything (builds all images, starts all 8 containers)
docker compose up --build

# In a second terminal — seed the dispatch queue
python scripts/seed_tasks.py

# Open the dashboard
# http://localhost
```

The simulator starts generating robot telemetry automatically. You'll see the warehouse map populate within 2–3 seconds.

**Service API docs (auto-generated by FastAPI):**

| Service | Swagger UI |
|:---|:---|
| Telemetry | http://localhost:8001/docs |
| Dispatch | http://localhost:8002/docs |
| Analytics | http://localhost:8003/docs |
| WebSocket Gateway | http://localhost:8004/health |

---

## What This Demonstrates

- **Distributed systems design** — 5 services communicate exclusively through Redis Streams; no service calls another directly
- **Applied algorithms** — TOPSIS implemented from first principles, not a library call; full mathematical pipeline in under 100 lines of NumPy
- **Real-time data engineering** — telemetry → Redis consumer group → WebSocket broadcast → React state update in < 50 ms
- **Production infrastructure thinking** — Nginx as the single public gateway, Consumer Groups for fault-tolerant task processing, pre-built frontend, environment-separated Compose files
- **Simulation engineering** — realistic robot behavioral model (battery curves, failure probabilities, obstacle dynamics) that generates a genuinely messy dispatch environment
- **Full-stack delivery** — PostgreSQL schema to browser dashboard, deployed end-to-end in a single command

---

<div align="center">

---

**Built by Niyati**  
B.Tech Computer Science Engineering · Thapar Institute of Engineering and Technology

[![GitHub](https://img.shields.io/badge/GitHub-Niyati001-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Niyati001)

---

</div>
