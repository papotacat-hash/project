# Sistema de Gestión Documental y Asistencia Legal - Municipalidad Distrital de Mazán

Esqueleto inicial del proyecto Django para gestión documental inteligente.

Tecnologías: Django, Django REST Framework, PostgreSQL, Celery, Redis, OpenAI, Tesseract OCR.

Instrucciones rápidas:

1. Crear y activar un entorno virtual.
2. Instalar dependencias: `pip install -r requirements.txt`.
3. Crear archivo `.env` basado en `.env.example`.
4. Ejecutar migraciones: `python manage.py migrate`.
5. Crear superusuario: `python manage.py createsuperuser`.
6. Correr servidor: `python manage.py runserver`.
7. Levantar Redis y Celery para tareas en background.

Docker (opcional):

1. Construir y levantar servicios (Postgres, Redis, app, worker):

```bash
docker-compose up --build
```

Notas sobre OCR y PDF:
- Para procesar PDFs se usa `pdf2image` que requiere `poppler` instalado en el sistema.
- En entornos Docker, `poppler-utils` se instala en la imagen (ver `Dockerfile`).
- Si `tesseract` o `poppler` están en rutas no estándar, configure `POPPLER_PATH` y `TESSERACT_CMD` en `.env`.

Pruebas y CI
-----------

Ejecutar tests locales:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py test
```

Integración continua:

Se incluye un workflow de GitHub Actions en `.github/workflows/ci.yml` que instala dependencias, crea migraciones y ejecuta tests usando servicios `postgres` y `redis`.

Despliegue en producción
------------------------

Recomendación general: usar `docker-compose.prod.yml` para orquestar servicios (Postgres, Redis, Gunicorn, Celery y Nginx) y gestionar certificados TLS con Let's Encrypt.

1. Preparar dominio y DNS apuntando al servidor.
2. Copiar `.env.prod.example` a `.env.prod` y completar valores (clave secreta, contraseñas, `ALLOWED_HOSTS`, etc.).
3. Obtener certificados TLS (ejemplo usando Certbot en el host) y montarlos en el contenedor `nginx` en `/etc/letsencrypt`.

Comandos básicos:

```bash
# Construir y levantar en segundo plano
docker-compose -f docker-compose.prod.yml up -d --build

# Ejecutar migraciones (si no se ejecutaron en entrypoint)
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate --noinput

# Recolectar assets estáticos
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput

# Ver logs
docker-compose -f docker-compose.prod.yml logs -f web
```

Notas importantes:
- Asegúrate de poner `DEBUG=False` en `.env.prod` y configurar `ALLOWED_HOSTS`.
- Configura un sistema de backups para la base de datos (`pg_dump`) y volúmenes `media`.
- Para la renovación automática de certificados LETSENCRYPT, puedes usar `certbot` en el host y montar `/etc/letsencrypt` en el contenedor `nginx`, o usar un reverse-proxy gestionado (p. ej. Traefik) que automatice la obtención de certificados.
- Revisa `nginx/conf.d/mazan.conf` y reemplaza `your.domain.tld` por tu dominio real; ajusta rutas de certificado si usas un proveedor diferente.

Escalado y disponibilidad:
- Considera separar la base de datos en un servicio gestionado (RDS/CloudSQL) para alta disponibilidad.
- Usa un registry privado (DockerHub/Container Registry) para almacenar imágenes y desplegarlas con CI/CD.
- Monitorea con Prometheus/Grafana y centraliza logs con ELK/Graylog.



