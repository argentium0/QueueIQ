#!/usr/bin/env bash
set -euo pipefail

# Script to run inside the Azure Ubuntu VM to initialize k3s
echo "=== Installing k3s lightweight Kubernetes ==="
curl -sfL https://get.k3s.io | sh -s - --write-kubeconfig-mode 644

# Setup kubectl shortcut and permissions for current user
mkdir -p "${HOME}/.kube"
sudo cp /etc/rancher/k3s/k3s.yaml "${HOME}/.kube/config"
sudo chown $(id -u):$(id -g) "${HOME}/.kube/config"

echo "=== Verifying k3s cluster status ==="
kubectl get nodes -o wide

echo "=== Installing Helm 3 ==="
curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

echo "=========================================================="
echo " k3s & Helm installation successful!"
echo " Kubeconfig path: ${HOME}/.kube/config"
echo "=========================================================="
