# QueueIQ: Cloud-Native Virtual Queue Management & Service Analytics System

> **Course Project:** CSC418 - DevOps for Cloud Computing  
> **Institution:** COMSATS University Islamabad, Abbottabad Campus  
> **Architecture Edition:** SQLite Persistence Edition (Single replica, WAL mode, `Recreate` deployment strategy)

QueueIQ is a cloud-native virtual queuing platform designed for university service counters (such as document verification and fee submission). Students scan a QR code to receive a digital token and live queue position updates on their smartphones, staff manage service flows through an authenticated operator console, and administrators track operational metrics and congestion alerts.

---

## 🏛️ System Architecture

- **Frontend:** React 18, Vite, Tailwind CSS, Lucide Icons, QR Code generation.
- **Backend:** Python FastAPI, SQLite (WAL mode, `BEGIN IMMEDIATE` atomic transactions, busy timeout), Prometheus instrumentation.
- **Database Schema:** 
  - `services` (Document Verification, Fee Submission)
  - `counters` (Desk status: OPEN, BUSY, CLOSED)
  - `staff_users` (Roles: admin, operator)
  - `tickets` (FIFO queue, WAITING $\rightarrow$ CALLED $\rightarrow$ COMPLETED / CANCELLED / SKIPPED)
- **Containerization & CI/CD:** Docker multi-stage builds, Docker Compose, Declarative `Jenkinsfile`, Docker Hub.
- **Orchestration & Cloud:** Azure Ubuntu VM, k3s lightweight Kubernetes, PersistentVolumeClaim for `/data`, Traefik Ingress.
- **Observability:** Prometheus scraping `/metrics` + Grafana dashboards.

---

## 🚀 Quick Start (Local Development)

### 1. Prerequisites
- Python 3.11+
- Node.js 18+ and npm
- Docker and Docker Compose

### 2. Run with Docker Compose
To run the full stack (Frontend, Backend, and Persistent SQLite volume) in one command:
```bash
docker compose up --build
```
- **Frontend Portal:** [http://localhost:3000](http://localhost:3000)
- **Backend API & Swagger Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **Health Check:** [http://localhost:8000/health](http://localhost:8000/health)
- **Readiness Check:** [http://localhost:8000/ready](http://localhost:8000/ready)
- **Prometheus Metrics:** [http://localhost:8000/metrics](http://localhost:8000/metrics)

### 3. Run Manually

#### Backend
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

---

## 🔑 Default Credentials

| Role | Username | Password | Purpose |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `admin123` | View business analytics, clearance estimates, and congestion alerts |
| **Operator 1** | `operator1` | `operator123` | Manage Desk 1 (Verification) and call/serve tickets |
| **Operator 2** | `operator2` | `operator123` | Manage Desk 2 (Verification) |

---

## 🧪 Testing & Quality Assurance

### Run Unit, Integration & Concurrency Tests (Pytest)
Pytest spins up an isolated temporary SQLite database for each test run to verify token sequence generation, FIFO ordering, state transitions, authentication, and concurrency safety:
```bash
pytest tests -v
```

### Run Load & Contention Tests (Locust)
```bash
pip install locust
locust -f tests/locustfile.py --host http://localhost:8000
```
Open [http://localhost:8089](http://localhost:8089) to simulate concurrent student joins, polling, and ticket completion.

---

## 🔄 CI/CD Pipeline (Jenkins)

The included declarative `Jenkinsfile` executes the following automated pipeline:
1. **Checkout:** Pulls latest code from GitHub.
2. **Test:** Runs Pytest against an isolated test environment.
3. **Build Frontend:** Validates React build.
4. **Containerize:** Builds Docker images tagged with the Git commit SHA.
5. **Publish:** Pushes images to Docker Hub.
6. **Deploy:** Deploys manifests to k3s with updated image tags.
7. **Smoke Test:** Validates `/health` and `/ready` endpoints.
8. **Rollback (on failure):** Automatically executes `kubectl rollout undo` if rollout or smoke test fails.

---

## ☁️ Cloud Deployment (Azure & k3s)

1. Provision Azure VM:
   ```bash
   bash infra/azure_setup.sh
   ```
2. Connect and install k3s:
   ```bash
   ssh azureuser@<VM_PUBLIC_IP>
   bash infra/k3s_install.sh
   ```
3. Deploy QueueIQ:
   ```bash
   kubectl apply -f k8s/namespace.yaml
   kubectl apply -f k8s/configmap.yaml
   kubectl apply -f k8s/pvc.yaml
   kubectl apply -f k8s/backend-service.yaml
   kubectl apply -f k8s/frontend-service.yaml
   kubectl apply -f k8s/ingress.yaml
   kubectl apply -f k8s/backend-deployment.yaml
   kubectl apply -f k8s/frontend-deployment.yaml
   ```
4. Install Prometheus & Grafana:
   ```bash
   bash infra/helm_monitoring.sh
   ```

---

## 🛡️ DevOps Acceptance Demonstrations

1. **Kubernetes Self-Healing & Persistence:**
   - Delete backend pod: `kubectl delete pod -l app=queueiq-backend -n queueiq`
   - Observe replacement pod starts up and existing tickets remain intact from `/data/queueiq.db` via PVC.
2. **Version Update & Controlled Rollback:**
   - Check status: `kubectl rollout status deployment/queueiq-backend -n queueiq`
   - Rollback: `kubectl rollout undo deployment/queueiq-backend -n queueiq`
3. **Automated CI Gating:**
   - Push a breaking change into a feature branch; observe Jenkins test stage fails and halts deployment before reaching production.
