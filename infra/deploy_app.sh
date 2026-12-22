#!/usr/bin/env bash
set -euo pipefail

echo "=========================================================="
echo " Starting QueueIQ Cloud Deployment on Kubernetes (k3s)"
echo "=========================================================="

# 1. Install k3s if not installed
if ! command -v k3s &>/dev/null; then
    echo "=== Installing k3s lightweight Kubernetes ==="
    curl -sfL https://get.k3s.io | sh -s - --write-kubeconfig-mode 644
fi

# Ensure kubeconfig permissions
mkdir -p "${HOME}/.kube"
sudo cp -f /etc/rancher/k3s/k3s.yaml "${HOME}/.kube/config"
sudo chown -R $(id -u):$(id -g) "${HOME}/.kube"
export KUBECONFIG="${HOME}/.kube/config"

echo "=== Kubernetes Node Status ==="
kubectl get nodes -o wide

# 2. Clone or update repository
if [ -d "QueueIQ" ]; then
    echo "Updating existing QueueIQ repository..."
    cd QueueIQ
    git pull origin main
else
    echo "Cloning QueueIQ repository..."
    git clone https://github.com/argentium0/QueueIQ.git
    cd QueueIQ
fi

# 3. Apply manifests
echo "=== Applying Kubernetes Manifests ==="
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/backend-service.yaml
kubectl apply -f k8s/frontend-service.yaml
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/frontend-deployment.yaml
kubectl apply -f k8s/https-redirect.yaml
kubectl apply -f k8s/ingress.yaml

# 4. Wait for rollouts
echo "=== Waiting for Pods to be Healthy ==="
kubectl rollout status deployment/queueiq-backend -n queueiq --timeout=120s
kubectl rollout status deployment/queueiq-frontend -n queueiq --timeout=120s

echo "=== Deployment Overview ==="
kubectl get pods,svc,ingress,pvc -n queueiq -o wide

# 5. Extract host/public IP
PUBLIC_IP=$(curl -s https://api.ipify.org || echo "40.83.89.195")

echo "=========================================================="
echo " 🎉 QueueIQ is LIVE on Kubernetes!"
echo "=========================================================="
echo " 🌐 Student Portal:       http://${PUBLIC_IP}/"
echo " 📺 Public Display Board: http://${PUBLIC_IP}/display"
echo " 💻 Operator Console:     http://${PUBLIC_IP}/operator"
echo " 📊 Admin Analytics:      http://${PUBLIC_IP}/admin"
echo " 📖 Swagger API Docs:     http://${PUBLIC_IP}/docs"
echo " 📈 Prometheus Metrics:   http://${PUBLIC_IP}/metrics"
echo "=========================================================="
