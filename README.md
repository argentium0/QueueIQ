<div align="center">

# 🎫 QueueIQ

### *Next-Generation Cloud-Native Virtual Queue Management & Service Analytics*

**Transforming chaotic physical waiting lines into seamless digital queues with predictive capacity intelligence.**

<br/>

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3+-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-6.0+-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![Kubernetes](https://img.shields.io/badge/k3s-Orchestrated-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)](https://k3s.io)
[![Prometheus](https://img.shields.io/badge/Prometheus-Instrumented-E6522C?style=for-the-badge&logo=prometheus&logoColor=white)](https://prometheus.io)
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](LICENSE)

<br/>

[Key Features](#-key-features) •
[Architecture](#-system-architecture) •
[Quickstart](#-quickstart-docker-compose) •
[Portals & UX](#-four-dedicated-portals) •
[Adaptive Analytics](#-adaptive-capacity--congestion-detection) •
[CI/CD & K8s](#-cicd-pipeline--cloud-operations) •
[The Team](#-engineering-team)

</div>

---

## 🌟 Overview

Physical lines cause frustration, overcrowding, uneven counter utilization, and total lack of operational visibility. 

**QueueIQ** solves this by providing a unified, cloud-native virtual queuing ecosystem for university service counters (such as document verification and fee submission) and enterprise front-desks. Students scan a physical QR code on arrival to get an instant digital token and track their line position from their smartphone browser, staff serve tickets via a streamlined operator desk, while administrators leverage real-time business telemetry and proactive congestion alerts to dynamically scale counter capacity.

---

## ⚡ Key Features

- 📱 **Frictionless QR Check-In:** Students scan a counter QR code to receive a private digital token. Zero native app installs, zero SMS costs.
- 🔔 **Turn Notification System:** Real-time in-page alerts and pulsing visual badges notify students immediately when their token is summoned to a specific counter.
- 🛡️ **Zero-PII Public Calling Board:** High-visibility waiting hall display showing only summoned token numbers and assigned desk IDs, strictly safeguarding student privacy.
- 🔒 **Atomic Concurrency Engine:** Strict FIFO ticket dispatching backed by SQLite `BEGIN IMMEDIATE` transactions and WAL mode, guaranteeing zero double-claims or race conditions under load.
- 📈 **Predictive Capacity Planning:** Continuously calculates mean service durations and queue clearance time estimates ($\lceil \frac{\text{waiting}}{\text{active desks}} \rceil \times \bar{t}_{\text{service}}$), automatically triggering congestion warnings when wait times exceed SLA thresholds (30 mins).
- ☸️ **Resilient Cloud Delivery:** Engineered for Kubernetes (**k3s**) with PersistentVolumeClaim state durability, single-replica `Recreate` deployment strategy, and declarative **Jenkins** CI/CD with automated rollback on health failure.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph Clients["Clients & Displays"]
        SP["📱 Student Smartphone<br/>(QR Check-in & Live Tracking)"]
        OC["💻 Operator Console<br/>(Desk Controls & Call Next)"]
        PD["🖥️ Public Calling Board<br/>(Wall / Hall TV Display)"]
        AD["📊 Admin Dashboard<br/>(Analytics & Congestion Alert)"]
    end

    subgraph IngressLayer["Cloud Ingress & Networking"]
        ING["🔀 HTTPS Ingress (Traefik / NGINX)"]
    end

    subgraph FrontendService["Presentation Layer"]
        REACT["⚛️ React 18 + Vite SPA<br/>(Tailwind CSS & Lucide Icons)"]
    end

    subgraph BackendService["Core Application Layer"]
        API["⚡ Python FastAPI Server<br/>(REST API + Auth + State Machine)"]
    end

    subgraph StorageLayer["Data & Persistence"]
        DB[("💾 SQLite 3 Engine<br/>WAL Mode + Immediate Locks")]
        PVC["🗄️ Kubernetes PersistentVolumeClaim<br/>(/data/queueiq.db)"]
        DB --- PVC
    end

    subgraph ObservabilityLayer["Observability & Telemetry"]
        PROM["🔥 Prometheus<br/>(Scraping /metrics)"]
        GRAF["📈 Grafana Dashboards<br/>(Latency, Pod Restarts, Queue Saturation)"]
    end

    SP & OC & PD & AD --> ING
    ING --> REACT
    ING --> API
    REACT -.->|REST / Polling (2.5s)| API
    API --> DB
    PROM -->|Scrapes Telemetry| API
    GRAF -->|Queries Metrics| PROM
```

---

## 📱 Four Dedicated Portals

| Portal | Intended User | Key Capabilities |
| :--- | :--- | :--- |
| **Student Portal** | Students / Visitors | • Scan QR to join service queue (Verification, Accounts)<br>• Private token persistence in `localStorage` across page reloads<br>• Real-time queue position counter & estimated wait time<br>• Turn notification alert with destination desk guidance<br>• Self-service ticket cancellation |
| **Operator Console** | Desk Operators | • Secure staff authentication (`operator1` / `operator123`)<br>• Desk assignment & Open/Close toggle<br>• Atomic FIFO "Call Next Student" button<br>• Live elapsed service duration tracker<br>• One-click Complete and Skip actions |
| **Public Calling Board** | Waiting Area Displays | • High-contrast, dark-mode TV/wall monitor design<br>• Large-format summoned token numbers with counter destinations<br>• Live waiting count summary per service category<br>• Zero Personally Identifiable Information (PII) |
| **Admin Dashboard** | Operations & Deans | • Real-time operational metrics (throughput, avg wait, avg service)<br>• Dropoff analysis (cancellation % and skip %)<br>• Hourly arrival histogram (peak hour identification)<br>• **Congestion Alert Banner** with recommended counter actions |

---

## 📊 Adaptive Capacity & Congestion Detection

QueueIQ features a continuous closed-loop analytics engine that calculates:

$$\text{Clearance Time Estimate} = \left\lceil \frac{\text{Waiting Tickets}}{\text{Active Desks}} \right\rceil \times \bar{t}_{\text{recent service duration}}$$

```
┌────────────────────────────────────────────────────────────────────────┐
│ ⚠️ CONGESTION ALERT: Additional Counter Recommended                    │
│ Estimated clearance time (42 mins) exceeds configured 30m SLA.         │
│ Action: Instruct staff to open Desk 2 or Desk 3 immediately.           │
└────────────────────────────────────────────────────────────────────────┘
```

If active desks are closed while students are waiting, or if the estimated clearance time exceeds the configured threshold ($30\text{ minutes}$), the admin dashboard immediately triggers a visual alert and automated counter recommendation.

---

## 🚀 Quickstart (Docker Compose)

Spin up the complete QueueIQ production stack (Frontend, Backend, and Persistent SQLite Storage) with a single command:

```bash
docker compose up --build
```

### Access URLs:
- **Web Application:** [TO BE SHARED](http://localhost:3000)
- **API Documentation (Swagger):** [TO BE SHARED](http://localhost:8000/docs)
- **Liveness Probe:** [TO BE SHARED](http://localhost:8000/health)
- **Database Readiness Probe:** [TO BE SHARED](http://localhost:8000/ready)
- **Prometheus Telemetry:** [TO BE SHARED](http://localhost:8000/metrics)

### Default Credentials:
| Username | Password | Role |
| :--- | :--- | :--- |
| `admin` | `admin123` | Administrator (Full Analytics & Capacity Planning) |
| `operator1` | `operator123` | Counter Staff (Verification Desk) |
| `operator2` | `operator123` | Counter Staff (Verification Desk) |

---

## 🛠️ Local Development

### 1. Backend Setup
```bash
cd backend
python -m venv .venv

# On Windows:
.venv\Scripts\activate
# On Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 3. Automated Testing (Pytest)
Run the automated test suite against an isolated, temporary SQLite database to verify token sequencing, FIFO transitions, concurrency safety, and analytics:
```bash
pytest tests -v
```

### 4. Load & Stress Testing (Locust)
Simulate dozens of concurrent students checking in, polling queue status, and counter throughput:
```bash
pip install locust
locust -f tests/locustfile.py --host http://localhost:8000
```
Open [http://localhost:8089](http://localhost:8089) to execute the load scenario.

---

## 🔄 CI/CD Pipeline & Cloud Operations

The repository features an enterprise declarative **Jenkinsfile** implementing an automated quality gate:

```
[Git Commit] ➔ [Pytest Isolated DB] ➔ [React Build] ➔ [Docker Build & Tag SHA]
                      │
                      ▼
[Rollback if Failed]  [Smoke Test Probe]  [Deploy to k3s Cluster]  [Docker Hub Push]
```

### Key Kubernetes Specifications:
- **Stateful Persistence:** Local filesystem `PersistentVolumeClaim` (backed by k3s `local-path`) mounts `/data` to persist `queueiq.db`, `queueiq.db-wal`, and `queueiq.db-shm` across pod disruptions.
- **Single-Writer Safety:** Backend deployment utilizes `strategy: type: Recreate` to ensure zero overlapping lock writers during rolling updates.
- **Self-Healing Verification:** Deleting the active backend pod (`kubectl delete pod -l app=queueiq-backend -n queueiq`) triggers immediate replacement while ticket state remains 100% intact.
- **Controlled Rollback:** Automatically triggers `kubectl rollout undo deployment/queueiq-backend -n queueiq` if public smoke test health checks fail.

---

## 👥 Engineering Team

QueueIQ was engineered as a collaborative cloud-native DevOps project for **CSC418: DevOps for Cloud Computing** at **COMSATS University Islamabad, Abbottabad Campus**:

<br/>

<div align="center">

| Contributor | GitHub Profile | Primary Engineering Focus |
| :--- | :--- | :--- |
| **Muhammad Abdullah** | [@argentium0](https://github.com/argentium0) | **Lead Backend & Database Architect**<br>• Core SQLite WAL engine, atomic FIFO locking & auth<br>• FastAPI REST API, Prometheus telemetry & Pytest suite |
| **Mahnoor Sardar** | [@mahnoor-sardar](https://github.com/mahnoor-sardar) | **Frontend & Student Experience Engineer**<br>• React + Vite application architecture & Tailwind CSS tokens<br>• Student Virtual Queue Portal & dynamic QR code generator |
| **Syed Hanzala Abid** | [@ghazi235](https://github.com/ghazi235) | **Operations & Business Analytics Engineer**<br>• Operator console with service timers & call-next actions<br>• High-visibility public calling board & capacity planning dashboard |
| **Abdul Ahad** | [@ksn21471-spec](https://github.com/ksn21471-spec) | **DevOps, CI/CD & Cloud Infrastructure Engineer**<br>• Multi-stage Dockerfiles & Docker Compose orchestration<br>• k3s Kubernetes manifests, Jenkins CI/CD & Azure IaC scripts |
| **Abdur Rehman Jadoon** | [@arjadoon](https://github.com/ksn21471-spec) | **DevOps Engineer**<br>• Operator console with service timers & call-next actionsn<br>• k3s Kubernetes manifests, Jenkins CI/CD & Azure IaC scripts |
</div>

<br/>

---

<div align="center">
<sub>Designed and built with ❤️ by the QueueIQ Team • Licensed under the MIT License</sub>
</div>
