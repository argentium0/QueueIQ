#!/usr/bin/env bash
set -euo pipefail

echo "=========================================================="
echo " Installing Prometheus & Grafana Monitoring Stack (Helm)"
echo "=========================================================="

# 1. Ensure KUBECONFIG is set for k3s
if [ ! -f "${HOME}/.kube/config" ] && [ -f /etc/rancher/k3s/k3s.yaml ]; then
    mkdir -p "${HOME}/.kube"
    sudo cp -f /etc/rancher/k3s/k3s.yaml "${HOME}/.kube/config"
    sudo chown -R "$(id -u):$(id -g)" "${HOME}/.kube"
fi
export KUBECONFIG="${HOME}/.kube/config"

# 2. Install Helm 3 if not already present
if ! command -v helm &>/dev/null; then
    echo "=== Installing Helm 3 ==="
    curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
fi

# 3. Add Prometheus Community Helm repository
echo "=== Adding Helm Repositories ==="
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts --force-update
helm repo update

# 4. Create monitoring namespace
kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -

# 5. Install kube-prometheus-stack (tuned for single-node k3s VM)
echo "=== Deploying kube-prometheus-stack (Prometheus + Grafana) ==="
cat <<'EOF' | helm upgrade --install prometheus-stack prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --timeout 10m \
  -f -
alertmanager:
  enabled: false

kubeControllerManager:
  enabled: false
kubeScheduler:
  enabled: false
kubeEtcd:
  enabled: false
kubeProxy:
  enabled: false

prometheus:
  service:
    type: ClusterIP
  prometheusSpec:
    retention: 7d
    serviceMonitorSelectorNilUsesHelmValues: false
    resources:
      requests:
        cpu: 100m
        memory: 256Mi
      limits:
        cpu: 500m
        memory: 768Mi

grafana:
  adminUser: admin
  service:
    type: ClusterIP
  grafana.ini:
    server:
      root_url: "%(protocol)s://%(domain)s/grafana/"
      serve_from_sub_path: true
  ingress:
    enabled: true
    ingressClassName: traefik
    path: /grafana
    pathType: Prefix
  sidecar:
    dashboards:
      enabled: true
      label: grafana_dashboard
      labelValue: "1"
  resources:
    requests:
      cpu: 50m
      memory: 128Mi
    limits:
      cpu: 300m
      memory: 384Mi
EOF

# 6. Create ServiceMonitor to scrape QueueIQ FastAPI /metrics
echo "=== Creating ServiceMonitor for QueueIQ Backend ==="
cat <<'EOF' | kubectl apply -f -
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: queueiq-backend-monitor
  namespace: monitoring
  labels:
    release: prometheus-stack
spec:
  selector:
    matchLabels:
      app: queueiq-backend
  namespaceSelector:
    matchNames:
      - queueiq
  endpoints:
    - port: http
      path: /metrics
      interval: 10s
EOF

# 7. Auto-provision a custom QueueIQ Grafana Dashboard
echo "=== Provisioning QueueIQ Telemetry Dashboard in Grafana ==="
cat <<'EOF' | kubectl apply -f -
apiVersion: v1
kind: ConfigMap
metadata:
  name: queueiq-grafana-dashboard
  namespace: monitoring
  labels:
    grafana_dashboard: "1"
data:
  queueiq-overview.json: |
    {
      "id": null,
      "uid": "queueiq-live-ops",
      "title": "QueueIQ — Live Service & Telemetry Overview",
      "tags": ["queueiq", "devops", "fastapi"],
      "timezone": "browser",
      "schemaVersion": 38,
      "refresh": "5s",
      "panels": [
        {
          "id": 1,
          "type": "stat",
          "title": "Active Open Counters",
          "gridPos": { "x": 0, "y": 0, "w": 8, "h": 6 },
          "targets": [{ "expr": "queueiq_active_counters", "legendFormat": "Open Counters" }]
        },
        {
          "id": 2,
          "type": "stat",
          "title": "Total Waiting Tickets",
          "gridPos": { "x": 8, "y": 0, "w": 8, "h": 6 },
          "targets": [{ "expr": "sum(queueiq_waiting_tickets)", "legendFormat": "Waiting" }]
        },
        {
          "id": 3,
          "type": "stat",
          "title": "Completed Tickets Total",
          "gridPos": { "x": 16, "y": 0, "w": 8, "h": 6 },
          "targets": [{ "expr": "sum(queueiq_completed_tickets_total)", "legendFormat": "Completed" }]
        },
        {
          "id": 4,
          "type": "timeseries",
          "title": "Waiting Queue Depth by Service",
          "gridPos": { "x": 0, "y": 6, "w": 12, "h": 8 },
          "targets": [{ "expr": "queueiq_waiting_tickets", "legendFormat": "{{service_name}}" }]
        },
        {
          "id": 5,
          "type": "timeseries",
          "title": "HTTP Request Rate (req/sec)",
          "gridPos": { "x": 12, "y": 6, "w": 12, "h": 8 },
          "targets": [{ "expr": "sum by (endpoint) (rate(http_requests_total[1m]))", "legendFormat": "{{endpoint}}" }]
        },
        {
          "id": 6,
          "type": "timeseries",
          "title": "Backend API Latency (p95 seconds)",
          "gridPos": { "x": 0, "y": 14, "w": 12, "h": 8 },
          "targets": [{ "expr": "histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))", "legendFormat": "p95 latency" }]
        },
        {
          "id": 7,
          "type": "timeseries",
          "title": "Backend Resident Memory (MB)",
          "gridPos": { "x": 12, "y": 14, "w": 12, "h": 8 },
          "targets": [{ "expr": "process_resident_memory_bytes{namespace=\"queueiq\"} / 1024 / 1024", "legendFormat": "Memory (MB)" }]
        }
      ]
    }
EOF

echo "=== Waiting for Grafana pod to become Ready ==="
kubectl rollout status deployment/prometheus-stack-grafana -n monitoring --timeout=180s

PUBLIC_IP=$(curl -s https://api.ipify.org || echo "40.83.89.195")
GRAFANA_PASS=$(kubectl get secret -n monitoring prometheus-stack-grafana -o jsonpath="{.data.admin-password}" | base64 -d)

echo "=========================================================="
echo " Monitoring Stack Installed Successfully!"
echo "=========================================================="
kubectl get pods -n monitoring
echo "----------------------------------------------------------"
echo " Grafana URL:      http://${PUBLIC_IP}/grafana"
echo " Grafana User:     admin"
echo " Grafana Password: ${GRAFANA_PASS}"
echo " Dashboard Name:   QueueIQ — Live Service & Telemetry Overview"
echo "=========================================================="
