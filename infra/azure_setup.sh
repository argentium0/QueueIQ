#!/usr/bin/env bash
set -euo pipefail

# QueueIQ Azure Infrastructure Provisioning Script
# Requirements: Azure CLI (az) logged in

RESOURCE_GROUP="rg-queueiq-devops"
LOCATION="eastus"
VM_NAME="vm-queueiq-node"
VM_IMAGE="Ubuntu2204"
VM_SIZE="Standard_B2s" # 2 vCPUs, 4 GiB RAM (fits k3s, Jenkins agent & Prometheus)
ADMIN_USERNAME="azureuser"
SSH_KEY_PATH="${HOME}/.ssh/id_rsa.pub"

echo "=== 1. Creating Resource Group: ${RESOURCE_GROUP} ==="
az group create --name "${RESOURCE_GROUP}" --location "${LOCATION}"

echo "=== 2. Creating Network Security Group (NSG) and Rules ==="
NSG_NAME="nsg-queueiq"
az network nsg create --resource-group "${RESOURCE_GROUP}" --name "${NSG_NAME}"

# Allow SSH (Port 22)
az network nsg rule create --resource-group "${RESOURCE_GROUP}" --nsg-name "${NSG_NAME}" \
  --name "Allow-SSH" --priority 1000 --direction Inbound --access Allow \
  --protocol Tcp --source-address-prefixes '*' --source-port-ranges '*' \
  --destination-port-ranges 22

# Allow HTTP (Port 80)
az network nsg rule create --resource-group "${RESOURCE_GROUP}" --nsg-name "${NSG_NAME}" \
  --name "Allow-HTTP" --priority 1010 --direction Inbound --access Allow \
  --protocol Tcp --source-address-prefixes '*' --source-port-ranges '*' \
  --destination-port-ranges 80

# Allow HTTPS (Port 443)
az network nsg rule create --resource-group "${RESOURCE_GROUP}" --nsg-name "${NSG_NAME}" \
  --name "Allow-HTTPS" --priority 1020 --direction Inbound --access Allow \
  --protocol Tcp --source-address-prefixes '*' --source-port-ranges '*' \
  --destination-port-ranges 443

# Allow Jenkins / NodePort if accessed directly (Port 8080)
az network nsg rule create --resource-group "${RESOURCE_GROUP}" --nsg-name "${NSG_NAME}" \
  --name "Allow-Jenkins" --priority 1030 --direction Inbound --access Allow \
  --protocol Tcp --source-address-prefixes '*' --source-port-ranges '*' \
  --destination-port-ranges 8080

echo "=== 3. Creating Virtual Machine: ${VM_NAME} ==="
az vm create \
  --resource-group "${RESOURCE_GROUP}" \
  --name "${VM_NAME}" \
  --image "${VM_IMAGE}" \
  --size "${VM_SIZE}" \
  --admin-username "${ADMIN_USERNAME}" \
  --ssh-key-values "${SSH_KEY_PATH}" \
  --nsg "${NSG_NAME}" \
  --public-ip-sku Standard

PUBLIC_IP=$(az vm show -d -g "${RESOURCE_GROUP}" -n "${VM_NAME}" --query publicIps -o tsv)
echo "=========================================================="
echo " Provisioning complete!"
echo " VM Public IP: ${PUBLIC_IP}"
echo " Connect using: ssh ${ADMIN_USERNAME}@${PUBLIC_IP}"
echo "=========================================================="
