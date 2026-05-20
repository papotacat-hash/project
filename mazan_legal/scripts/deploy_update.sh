#!/bin/bash
#set -euo pipefail
set -e

DEPLOY_DIR=${1:-/srv/mazan_legal}
REPO_URL=${2:-git@github.com:your-org/mazan_legal.git}
BRANCH=${3:-main}

echo "Deploy update script running for ${DEPLOY_DIR} (branch: ${BRANCH})"

if [ ! -d "${DEPLOY_DIR}" ]; then
  echo "Error: deploy dir ${DEPLOY_DIR} does not exist"
  exit 1
fi

cd "${DEPLOY_DIR}"

if [ -d ".git" ]; then
  echo "Repository exists, fetching and resetting to origin/${BRANCH}"
  git fetch --all --prune
  git checkout ${BRANCH}
  git reset --hard origin/${BRANCH}
else
  echo "Cloning repository ${REPO_URL} into ${DEPLOY_DIR}"
  git clone -b ${BRANCH} ${REPO_URL} ${DEPLOY_DIR}
fi

# Ensure latest images are pulled and services restarted
if command -v docker >/dev/null 2>&1; then
  echo "Pulling latest images and restarting compose services"
  docker compose -f "${DEPLOY_DIR}/docker-compose.prod.yml" pull || true
  docker compose -f "${DEPLOY_DIR}/docker-compose.prod.yml" up -d --remove-orphans
else
  echo "Docker not found; skipping docker compose steps"
fi

# Restart systemd service if exists
if systemctl list-units --type=service --all | grep -q mazan_legal.service; then
  echo "Restarting mazan_legal.service"
  systemctl restart mazan_legal.service || true
fi

echo "Deploy update completed."
