#!/usr/bin/env bash
set -euo pipefail

# QueueIQ Azure Infrastructure Provisioning Script
# Allowed regions in student subscription: eastasia, indiasouthcentral, polandcentral, malaysiawest, uaenorth

RESOURCE_GROUP="rg-queueiq-devops"
LOCATION="${1:-eastasia}"
VM_NAME="vm-queueiq-node"
VM_IMAGE="Ubuntu2204"
ADMIN_USERNAME="azureuser"

echo "=== Target Region: ${LOCATION} ==="

# Clean up any previous empty group in another region
if az group exists --name "${RESOURCE_GROUP}" | grep -q "true"; then
    CURRENT_LOC=$(az group show --name "${RESOURCE_GROUP}" --query location -o tsv)
    if [ "${CURRENT_LOC}" != "${LOCATION}" ]; then
        echo "Deleting old resource group located in ${CURRENT_LOC}..."
        az group delete --name "${RESOURCE_GROUP}" --yes
    fi
fi

echo "=== 1. Creating Resource Group: ${RESOURCE_GROUP} in ${LOCATION} ==="
az group create --name "${RESOURCE_GROUP}" --location "${LOCATION}"

echo "=== 2. Creating Network Security Group (NSG) and Rules ==="
NSG_NAME="nsg-queueiq"
az network nsg create --resource-group "${RESOURCE_GROUP}" --name "${NSG_NAME}" --location "${LOCATION}"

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
CANDIDATE_SIZES=("Standard_B2s" "Standard_B2as_v2" "Standard_B2als_v6" "Standard_D2s_v3" "Standard_B1ms")
VM_CREATED=false

for SIZE in "${CANDIDATE_SIZES[@]}"; do
    echo "Attempting to create VM with size: ${SIZE} in ${LOCATION}..."
    if az vm create \
      --resource-group "${RESOURCE_GROUP}" \
      --name "${VM_NAME}" \
      --location "${LOCATION}" \
      --image "${VM_IMAGE}" \
      --size "${SIZE}" \
      --admin-username "${ADMIN_USERNAME}" \
      --generate-ssh-keys \
      --nsg "${NSG_NAME}" \
      --public-ip-sku Standard; then
        echo "VM created successfully with size ${SIZE}!"
        VM_CREATED=true
        break
    else
        echo "Size ${SIZE} failed or restricted in ${LOCATION}. Trying next candidate..."
    fi
done

if [ "$VM_CREATED" = false ]; then
    echo "Error: Could not allocate any candidate VM size in ${LOCATION}."
    exit 1
fi

PUBLIC_IP=$(az vm show -d -g "${RESOURCE_GROUP}" -n "${VM_NAME}" --query publicIps -o tsv)
echo "=========================================================="
echo " Provisioning complete!"
echo " VM Public IP: ${PUBLIC_IP}"
echo " Connect using: ssh ${ADMIN_USERNAME}@${PUBLIC_IP}"
echo "=========================================================="
