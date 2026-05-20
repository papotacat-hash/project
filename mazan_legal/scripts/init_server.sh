#!/bin/bash
set -euo pipefail

# Uso: sudo ./scripts/init_server.sh /srv/mazan_legal deployer
# Este script prepara un servidor Ubuntu para desplegar el proyecto:
# - crea usuario (si no existe)
# - instala docker & docker-compose (si faltan)
# - crea directorio de despliegue y permisos
# - crea un servicio systemd simple para lanzar docker compose

DEPLOY_DIR=${1:-/srv/mazan_legal}
DEPLOY_USER=${2:-deployer}

if [ $(id -u) -ne 0 ]; then
  echo "Run as root: sudo $0 [deploy_dir] [deploy_user]"
  exit 1
fi

echo "Preparando servidor para despliegue en ${DEPLOY_DIR} (usuario: ${DEPLOY_USER})"

# Crear usuario si no existe
if id -u "$DEPLOY_USER" >/dev/null 2>&1; then
  echo "Usuario $DEPLOY_USER ya existe"
else
  echo "Creando usuario $DEPLOY_USER"
  adduser --disabled-password --gecos "" "$DEPLOY_USER"
fi

echo "Instalando Docker y dependencias si es necesario"
if ! command -v docker >/dev/null 2>&1; then
  apt-get update
  apt-get install -y apt-transport-https ca-certificates curl gnupg lsb-release
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" > /etc/apt/sources.list.d/docker.list
  apt-get update
  apt-get install -y docker-ce docker-ce-cli containerd.io
fi

if ! docker compose version >/dev/null 2>&1; then
  echo "Instalando docker compose plugin"
  mkdir -p /usr/libexec/docker/cli-plugins || true
  DOCKER_COMPOSE_VERSION="2.20.2"
  curl -SL https://github.com/docker/compose/releases/download/v${DOCKER_COMPOSE_VERSION}/docker-compose-linux-x86_64 -o /usr/libexec/docker/cli-plugins/docker-compose
  chmod +x /usr/libexec/docker/cli-plugins/docker-compose
fi

echo "Añadiendo $DEPLOY_USER al grupo docker"
usermod -aG docker "$DEPLOY_USER"

echo "Creando directorio de despliegue: ${DEPLOY_DIR}"
mkdir -p "$DEPLOY_DIR"
chown -R "$DEPLOY_USER":"$DEPLOY_USER" "$DEPLOY_DIR"

# Crear systemd unit para administrar docker compose (simple)
SERVICE_PATH="/etc/systemd/system/mazan_legal.service"
cat > "$SERVICE_PATH" <<'EOF'
[Unit]
Description=Mazan Legal Docker Compose
After=network.target docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/srv/mazan_legal
ExecStart=/usr/bin/docker compose -f /srv/mazan_legal/docker-compose.prod.yml up -d
ExecStop=/usr/bin/docker compose -f /srv/mazan_legal/docker-compose.prod.yml down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
EOF

echo "Recargando systemd y habilitando servicio"
systemctl daemon-reload
systemctl enable mazan_legal.service

echo "Instrucciones finales:
- Copia aquí tu docker-compose.prod.yml y .env.prod
- Como usuario $DEPLOY_USER: cd ${DEPLOY_DIR} && docker compose pull && docker compose up -d
- O simplemente: systemctl start mazan_legal.service
"

echo "Inicialización completada. Es recomendable reiniciar la sesión del usuario deployer para aplicar grupos."
