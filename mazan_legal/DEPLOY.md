# Preparar servidor y secrets para CI/CD y despliegues automáticos

Este documento describe los pasos recomendados para preparar el servidor y los `secrets` en GitHub para que el workflow `.github/workflows/deploy.yml` funcione correctamente.

## 1) Requisitos del servidor

- Sistema operativo: Ubuntu 22.04 LTS (recomendado) u otra distro soportada.
- Docker y Docker Compose instalados (o `docker compose` plugin disponible).
- Acceso SSH con una cuenta no-root (ej: `deployer`) que pueda ejecutar `docker-compose`.
- Puerto 22 abierto y puerto 80/443 para tráfico HTTP/HTTPS.

## 2) Preparar el servidor (comandos de ejemplo)

Ejecutar en el servidor (como administrador):

```bash
# Crear usuario deployer
sudo adduser --disabled-password --gecos "" deployer
# Añadir a docker group
sudo usermod -aG docker deployer
# Preparar directorio de despliegue
sudo mkdir -p /srv/mazan_legal
sudo chown deployer:deployer /srv/mazan_legal
# (Opcional) instalar docker & docker-compose
# Ubuntu example:
sudo apt update
sudo apt install -y docker.io docker-compose
sudo systemctl enable --now docker
```

Coloca tu `docker-compose.prod.yml` en `/srv/mazan_legal` y configura `.env.prod` con valores reales.

## 3) Configurar claves SSH y GitHub Secrets

- En GitHub repo → Settings → Secrets → Actions agrega:
  - `DEPLOY_HOST`: IP o dominio del servidor
  - `DEPLOY_USER`: nombre de usuario SSH (ej: deployer)
  - `DEPLOY_SSH_KEY`: clave privada SSH (sin passphrase o con passphrase administrada)
  - `DEPLOY_PORT`: (opcional) puerto SSH, por defecto `22`

- Genera un par de claves en tu máquina local si no tienes una:
```bash
ssh-keygen -t ed25519 -C "github-actions-deploy"
# Añade la clave pública al servidor (al usuario deployer):
ssh-copy-id -i ~/.ssh/id_ed25519.pub deployer@your.server.ip
```

- Pega la clave privada (`~/.ssh/id_ed25519`) en el secret `DEPLOY_SSH_KEY` en GitHub.

### Imágenes privadas en GHCR

Si publicas imágenes en `ghcr.io` con visibilidad privada, añade estos secrets en GitHub:

- `GHCR_USER`: tu usuario de GHCR (normalmente el nombre del owner)
- `GHCR_TOKEN`: un Personal Access Token con `read:packages` scope

El workflow de despliegue usará estos secrets para hacer `docker login` en el servidor antes de `docker-compose pull`.

## 4) Permisos del registro de imágenes (GHCR)

Si publicas imágenes en `ghcr.io` privadas, configura en el servidor un `docker login` con un PAT que tenga permiso de `read:packages`.
Puedes almacenarlo en el servidor con `docker login ghcr.io -u <user> -p <token>` o agregarlo al workflow para realizar `docker pull` con autenticación.

## 5) Flujo de despliegue (qué hace el workflow)

El workflow construye y publica imágenes en `ghcr.io` y luego se conecta por SSH al servidor para ejecutar:

```bash
cd /path/to/deployment
docker-compose pull
docker-compose -f docker-compose.prod.yml up -d --remove-orphans
```

Asegúrate de que el servidor tiene acceso a `ghcr.io` (si las imágenes son privadas, loguea con un token antes de ejecutar `docker-compose pull`).

## 6) Seguridad y buenas prácticas

- Mantén `DEPLOY_SSH_KEY` con acceso limitado a GitHub Actions y revoca/rota periódicamente.
- Usa `ufw` o firewall para exponer solo puertos necesarios.
- Configura backups automáticos para la base de datos.
- Considera un proxy inverso gestionado (Traefik) para TLS automático.

---

Si quieres, puedo generar un script automatizado que inicialice `/srv/mazan_legal`, copie archivos necesarios y configure `docker-compose` y `systemd` para arrancar en el boot. ¿Lo quieres ahora?

### Actualizaciones automáticas y timer (opcional)

He añadido un script `scripts/deploy_update.sh` y unidades systemd de ejemplo en `systemd/`:

- `scripts/deploy_update.sh`: actualiza el repositorio (fetch/reset o git clone), hace `docker compose pull` y `docker compose up -d`, y reinicia `mazan_legal.service`.
- `systemd/mazan_update.service`: unidad `oneshot` que ejecuta el script.
- `systemd/mazan_update.timer`: timer que invoca la unidad cada 6 horas.

Para instalar y habilitar el timer en el servidor:

```bash
# Copiar archivos al sistema
sudo cp systemd/mazan_update.service /etc/systemd/system/
sudo cp systemd/mazan_update.timer /etc/systemd/system/
sudo chown root:root /etc/systemd/system/mazan_update.*

# Recargar systemd y habilitar timer
sudo systemctl daemon-reload
sudo systemctl enable --now mazan_update.timer

# Ver estado del timer
systemctl list-timers | grep mazan_update
```

El timer ejecutará el script como el usuario configurado en la unidad (`deployer`). Asegúrate de que `deployer` tiene claves SSH para clonar el repositorio si usas `git@github.com`.

Si prefieres, puedo crear un `cron` alternativo o ajustar la periodicidad del timer.

## 7) Guía paso a paso para ejecutar en el servidor

Sigue estos comandos exactos en el servidor Ubuntu 22.04 para configurar el entorno y activar el despliegue.

### 7.1) Preparar al usuario y directorio de despliegue

```bash
sudo adduser --disabled-password --gecos "" deployer
sudo usermod -aG docker deployer
sudo mkdir -p /srv/mazan_legal
sudo chown deployer:deployer /srv/mazan_legal
```

### 7.2) Instalar Docker y Docker Compose

```bash
sudo apt update
sudo apt install -y apt-transport-https ca-certificates curl gnupg lsb-release
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io
sudo mkdir -p /usr/libexec/docker/cli-plugins
sudo curl -SL https://github.com/docker/compose/releases/download/v2.20.2/docker-compose-linux-x86_64 -o /usr/libexec/docker/cli-plugins/docker-compose
sudo chmod +x /usr/libexec/docker/cli-plugins/docker-compose
sudo systemctl enable --now docker
```

### 7.3) Configurar despliegue en `/srv/mazan_legal`

Copia estos archivos al servidor en `/srv/mazan_legal`:

- `docker-compose.prod.yml`
- `.env.prod`
- `scripts/deploy_update.sh`
- `systemd/mazan_update.service`
- `systemd/mazan_update.timer`

Asegúrate de que `deployer` es propietario de todo el directorio:

```bash
sudo chown -R deployer:deployer /srv/mazan_legal
```

### 7.4) Activar servicio y timer

```bash
sudo cp /srv/mazan_legal/systemd/mazan_update.service /etc/systemd/system/
sudo cp /srv/mazan_legal/systemd/mazan_update.timer /etc/systemd/system/
sudo chown root:root /etc/systemd/system/mazan_update.*
sudo systemctl daemon-reload
sudo systemctl enable --now mazan_update.timer
```

Verifica el timer:

```bash
systemctl list-timers | grep mazan_update
```

### 7.5) Ejecutar despliegue inicial manualmente

```bash
sudo -u deployer bash -lc 'cd /srv/mazan_legal && git clone -b main git@github.com:your-org/mazan_legal.git .'
sudo -u deployer bash -lc 'cd /srv/mazan_legal && docker compose pull'
sudo -u deployer bash -lc 'cd /srv/mazan_legal && docker compose -f docker-compose.prod.yml up -d --remove-orphans'
```

Si ya tienes el repositorio clonado, usa en cambio:

```bash
sudo -u deployer bash -lc 'cd /srv/mazan_legal && git fetch --all --prune && git checkout main && git reset --hard origin/main'
```

### 7.6) Comprobar logs y estado

```bash
sudo systemctl status mazan_update.timer
sudo systemctl status mazan_legal.service
sudo -u deployer bash -lc 'cd /srv/mazan_legal && docker compose -f docker-compose.prod.yml ps'
```

### 7.7) Variables específicas a reemplazar

- `your.domain.tld`: sustituye por el dominio real del proyecto.
- `your-org`: sustituye por el owner/org del repositorio en GitHub.
- `DEPLOY_USER`/`deployer`: usa el usuario de despliegue configurado.
- `.env.prod`: asegúrate de que contiene credenciales reales de Postgres, Redis, OpenAI y `ALLOWED_HOSTS`.

Si quieres, puedo escribir un archivo `SERVER_SETUP.md` con estos comandos y un ejemplo completo de `.env.prod` listo para copiar. 
}