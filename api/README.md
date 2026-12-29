# API de Misiones Startups

Monolito FastAPI con PostgreSQL. Consultá la [guía raíz](../README.md) para instalar, ejecutar pruebas y desplegar.

## Capas

- `app/main.py` gestiona HTTP, dependencias y cookies.
- `app/models.py` valida datos con Pydantic.
- `app/services.py` contiene reglas de negocio y autorización.
- `app/repositories.py` administra SQL y transacciones.

## Directorio

Las solicitudes requieren nombre, descripción, sector, localidad y correo privado. Los perfiles profesionales de fundadores requieren autorización explícita. La moderación debe comprobarla antes de publicar. Los perfiles compartidos se vinculan mediante identificadores estables.

## Rutas

Todas usan el prefijo /api/v1.

- GET /health
- GET /startups y /startups/{slug}, con q, city, category y stage
- GET /sectors
- GET /jobs y /jobs/{id}
- POST /submissions
- POST /admin/login y /admin/logout
- GET /admin/submissions
- POST /admin/submissions/{id}/approve o /reject

Los listados aceptan page y page_size. Solo las solicitudes aprobadas son públicas. Las sesiones usan cookies HttpOnly y tokens almacenados como resúmenes con clave.

## Producción

Usá HTTPS, secretos privados, respaldos, migraciones versionadas y límites de solicitudes. Cambiar la contraseña administrativa invalida las sesiones existentes.
