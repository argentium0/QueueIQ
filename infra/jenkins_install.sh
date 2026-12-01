#!/usr/bin/env bash
set -euo pipefail

echo "=========================================================="
echo " Installing Jenkins LTS + CI/CD Build Toolchain on VM"
echo "=========================================================="

# 1. Configure 2GB swapfile so 4GB RAM VM never OOMs during Jenkins + npm + docker builds
if [ ! -f /swapfile ]; then
    echo "=== Creating 2GB Swapfile for Build Stability ==="
    sudo fallocate -l 2G /swapfile
    sudo chmod 600 /swapfile
    sudo mkswap /swapfile
    sudo swapon /swapfile
    echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi

# 2. Install base CI dependencies: Java 21, Python 3 venv/pip, Docker Engine
echo "=== Installing Java 21, Python3-venv, and Docker Engine ==="
sudo apt-get update -y
sudo apt-get install -y --no-install-recommends \
    fontconfig openjdk-21-jre \
    python3 python3-venv python3-pip \
    docker.io ca-certificates curl gnupg

sudo systemctl enable --now docker

# 3. Install Node.js 20 LTS for frontend build stage
if ! command -v node &>/dev/null || [ "$(node -v | cut -d. -f1 | tr -d v)" -lt 18 ]; then
    echo "=== Installing Node.js 20 LTS ==="
    curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
    sudo apt-get install -y nodejs
fi

# 4. Install Jenkins LTS from official Debian repository
if ! command -v jenkins &>/dev/null; then
    echo "=== Adding Jenkins LTS Repository & Installing Jenkins ==="
    sudo wget -q -O /usr/share/keyrings/jenkins-keyring.asc \
      https://pkg.jenkins.io/debian-stable/jenkins.io-2026.key
    echo "deb [signed-by=/usr/share/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" | \
      sudo tee /etc/apt/sources.list.d/jenkins.list >/dev/null
    sudo apt-get update -y
    sudo apt-get install -y jenkins
fi

# 5. Tune Jenkins JVM memory (cap at 512MB to coexist smoothly with k3s & Prometheus)
echo "=== Configuring Jenkins JVM Heap Limit (-Xmx512m) ==="
sudo mkdir -p /etc/systemd/system/jenkins.service.d
cat <<'EOF' | sudo tee /etc/systemd/system/jenkins.service.d/override.conf >/dev/null
[Service]
Environment="JAVA_OPTS=-Djava.awt.headless=true -Xms256m -Xmx512m"
EOF

# 6. Grant least-privilege docker group access to jenkins user
sudo usermod -aG docker jenkins
sudo usermod -aG docker "${USER}"

sudo systemctl daemon-reload
sudo systemctl enable --now jenkins
sudo systemctl restart jenkins

# 7. Allow port 8080 if ufw is active
if command -v ufw &>/dev/null; then
    sudo ufw allow 8080/tcp >/dev/null 2>&1 || true
fi

# 8. Wait for Jenkins initial admin password file
echo "=== Waiting for Jenkins to initialize (port 8080)... ==="
for i in $(seq 1 30); do
    if sudo test -f /var/lib/jenkins/secrets/initialAdminPassword; then
        break
    fi
    sleep 2
done

PUBLIC_IP=$(curl -s https://api.ipify.org || echo "40.83.89.195")
INIT_PASS=$(sudo cat /var/lib/jenkins/secrets/initialAdminPassword)

echo "=========================================================="
echo " Jenkins CI/CD Server Installed Successfully!"
echo "=========================================================="
echo " Jenkins URL:            http://${PUBLIC_IP}:8080"
echo " Initial Admin Password: ${INIT_PASS}"
echo " Kubeconfig for Upload:  /etc/rancher/k3s/k3s.yaml"
echo "=========================================================="
