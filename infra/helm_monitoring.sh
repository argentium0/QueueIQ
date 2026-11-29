#!/usr/bin/env bash
set -euo pipefail

# Add Prometheus Community and Grafana Helm charts
echo "=== Adding Helm Repositories ==="
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Install kube-prometheus-stack in monitoring namespace
echo "=== Installing Prometheus & Grafana stack ==="
kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -

helm upgrade --install prometheus-stack prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --set grafana.service.type=ClusterIP \
  --set prometheus.service.type=ClusterIP \
  --set prometheus.prometheusSpec.serviceMonitorSelectorNilUsesHelmValues=false

echo "=== Creating ServiceMonitor for QueueIQ ==="
cat <<EOF | kubectl apply -f -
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

echo "=== Monitoring Stack Installed Successfully ==="
kubectl get pods -n monitoring
