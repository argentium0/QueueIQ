#!/usr/bin/env bash
set -euo pipefail

DOMAIN="${1:-queueiq-app.eastasia.cloudapp.azure.com}"
EMAIL="${2:-muhummadabdullah911@gmail.com}"

echo "=========================================================="
echo " Enabling Automatic Let's Encrypt HTTPS for ${DOMAIN}"
echo "=========================================================="

# 1. Ensure KUBECONFIG is configured
if [ ! -f "${HOME}/.kube/config" ] && [ -f /etc/rancher/k3s/k3s.yaml ]; then
    mkdir -p "${HOME}/.kube"
    sudo cp -f /etc/rancher/k3s/k3s.yaml "${HOME}/.kube/config"
    sudo chown -R "$(id -u):$(id -g)" "${HOME}/.kube"
fi
export KUBECONFIG="${HOME}/.kube/config"

# 2. Allow HTTPS port 443 in local UFW firewall if active
if command -v ufw &>/dev/null; then
    sudo ufw allow 443/tcp >/dev/null 2>&1 || true
fi

# 3. Install Helm if missing
if ! command -v helm &>/dev/null; then
    curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
fi

# 4. Install cert-manager via Helm
echo "=== Installing cert-manager (Let's Encrypt TLS Automation) ==="
helm repo add jetstack https://charts.jetstack.io --force-update
helm repo update

helm upgrade --install cert-manager jetstack/cert-manager \
  --namespace cert-manager \
  --create-namespace \
  --set crds.enabled=true \
  --wait \
  --timeout 5m

# 5. Create Let's Encrypt Production ClusterIssuer (HTTP-01 via Traefik)
echo "=== Creating Let's Encrypt ClusterIssuer (letsencrypt-prod) ==="
cat <<EOF | kubectl apply -f -
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    email: ${EMAIL}
    server: https://acme-v02.api.letsencrypt.org/directory
    privateKeySecretRef:
      name: letsencrypt-prod-account-key
    solvers:
      - http01:
          ingress:
            ingressClassName: traefik
EOF

# 6. Apply HTTPS redirect middleware & TLS-enabled QueueIQ Ingress
echo "=== Applying HTTPS Redirect Middleware & Ingress for ${DOMAIN} ==="
kubectl apply -f k8s/https-redirect.yaml
kubectl apply -f k8s/ingress.yaml

# 7. Also add TLS & HTTPS redirect to Grafana Ingress (if monitoring namespace exists)
if kubectl get ingress prometheus-stack-grafana -n monitoring &>/dev/null; then
    echo "=== Enabling HTTPS & Redirect on Grafana Ingress (/grafana) ==="
    kubectl annotate ingress prometheus-stack-grafana -n monitoring \
      cert-manager.io/cluster-issuer=letsencrypt-prod \
      traefik.ingress.kubernetes.io/router.middlewares="queueiq-redirect-https@kubernetescrd" --overwrite
    kubectl patch ingress prometheus-stack-grafana -n monitoring --type=merge -p "{
      \"spec\": {
        \"tls\": [{\"hosts\": [\"${DOMAIN}\"], \"secretName\": \"grafana-tls\"}],
        \"rules\": [{
          \"host\": \"${DOMAIN}\",
          \"http\": {
            \"paths\": [{
              \"path\": \"/grafana\",
              \"pathType\": \"Prefix\",
              \"backend\": {\"service\": {\"name\": \"prometheus-stack-grafana\", \"port\": {\"number\": 80}}}
            }]
          }
        }]
      }
    }"
fi

# 8. Wait for certificate to become Ready
echo "=== Waiting for Let's Encrypt Certificate Issuance (up to 120s)... ==="
kubectl wait --for=condition=Ready certificate/queueiq-tls -n queueiq --timeout=120s || true

echo "=== Certificate Status ==="
kubectl get certificate,order,challenge -A

echo "=========================================================="
echo " HTTPS Setup Complete!"
echo " Live HTTPS URL:  https://${DOMAIN}/"
echo " Grafana HTTPS:   https://${DOMAIN}/grafana/d/queueiq-live-ops"
echo "=========================================================="
