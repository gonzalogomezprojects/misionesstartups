<p align="center"><img src="docs/assets/silicon-misiones.png" alt="Silicon Misiones" width="370"></p>

# Misiones Startups

Directorio de iniciativas tecnológicas de Misiones, con búsqueda, filtros, perfiles de fundadores autorizados, vacantes y moderación de solicitudes. En el workshop trabajamos con datos ficticios.

El monorepo usa **pnpm workspaces**: [`web/`](web/README.md) contiene el portal Next.js, [`api/`](api/README.md) contiene la API FastAPI y [`compose.yaml`](compose.yaml) conecta ambos con PostgreSQL 17.

## Inicio local con Docker

Necesitás Git, Docker con Compose v2 y el motor en ejecución (contenedores Linux si usás Docker Desktop), Node.js 22.23 o posterior dentro de la serie 22 y pnpm 11.20.0. Para esta opción no necesitás instalar Python ni PostgreSQL en tu equipo.

1. Cloná el repositorio e instalá las dependencias del workspace:

   ```sh
   git clone https://github.com/gonzalogomezprojects/misionesstartups.git
   cd misionesstartups
   pnpm install --frozen-lockfile
   ```

2. Si todavía no existe `web/.env.docker`, copiá [la plantilla](web/.env.docker.example) con `cp web/.env.docker.example web/.env.docker` (PowerShell: `Copy-Item web/.env.docker.example web/.env.docker`). Generá dos valores distintos con el siguiente comando, uno para `ADMIN_PASSWORD` y otro para `POSTGRES_PASSWORD`. Guardalos en `web/.env.docker` y no compartas ese archivo. Para Compose usá la contraseña hexadecimal generada: se inserta en una URL de PostgreSQL y los caracteres reservados de una URL requieren codificación. Cambiar `POSTGRES_PASSWORD` ahí no cambia la contraseña de una base ya inicializada.

   ```sh
   node -e "console.log(require('node:crypto').randomBytes(32).toString('hex'))"
   ```

3. Desde la raíz, levantá los servicios y ejecutá el seed dos veces:

   ```sh
   pnpm run up
   pnpm run seed
   pnpm run seed
   ```

   Compose espera a PostgreSQL, ejecuta el servicio `migrations` y solo arranca la API si la migración termina correctamente. En una base nueva, la primera ejecución carga **6 startups y 6 vacantes ficticias**; la segunda no duplica filas ni cambia sus identificadores. Podés comparar `total` y los IDs después de cada ejecución en los listados de [startups](http://localhost:8000/api/v1/startups) y [vacantes](http://localhost:8000/api/v1/jobs). El seed es solo para Compose local, no para producción.

4. Abrí el [portal](http://localhost:3000) y seguí el recorrido de abajo. Si necesitás revisar registros, usá `pnpm run logs`. Para cerrar, ejecutá `pnpm run down`: conserva el volumen `postgres-data`. Para comprobar la persistencia, ejecutá `pnpm run up` otra vez con el mismo proyecto y consultá los listados **sin** volver a ejecutar el seed.

### Si ya tenés un volumen legado

Si `migrations` falla con `Revision 0001 requires an empty PostgreSQL schema`, consultá `docker compose --env-file web/.env.docker logs migrations`. El esquema legado no se convierte automáticamente: **no borres el volumen ni uses `stamp`** para marcarlo como migrado.

Detené el proyecto anterior con `pnpm run down` usando su nombre habitual para liberar los puertos. Antes de volver a levantar, elegí un nombre de proyecto nuevo, por ejemplo `startups-misiones-etapa6`: `export COMPOSE_PROJECT_NAME=startups-misiones-etapa6` (PowerShell: `$env:COMPOSE_PROJECT_NAME = 'startups-misiones-etapa6'`). Mantené ese nombre en todas las terminales donde ejecutes `up`, `seed`, `logs` o `down`. El proyecto nuevo tendrá su propio volumen `postgres-data`, sin tocar el anterior.

## Recorrido del estudiante

1. Abrí el [directorio](http://localhost:3000/startups), buscá **stock**, filtrá por **Semilla** y abrí Selva Digital. Compará sus fundadores con Yerba Data y probá después **comercios** y el sector **Software**.
2. En [Swagger](http://localhost:8000/docs), probá `GET /api/v1/startups` y seguí el [recorrido de una petición](api/README.md#recorrido-de-una-petición) para ubicar las capas de la API.
3. Entrá a [administración](http://localhost:3000/admin/login) con tu `ADMIN_PASSWORD`. Probá enviar y moderar una solicitud ficticia; comprobá que solo las aprobadas se publican.

## Desarrollo sin Compose: `.venv` y pnpm

Usá los mismos requisitos de Git, Node.js y pnpm. Además, necesitás Python 3.12 (verificá que `python` apunte a esa versión) y PostgreSQL 17 accesible por separado. Si Compose está activo, detenelo para liberar los puertos del portal y la API. Desde la raíz, con las dependencias del workspace ya instaladas:

```sh
python -m venv api/.venv
pnpm --filter api run setup
```

Los scripts de pnpm de la API usan `api/.venv` sin que tengas que activarlo. Copiá [el ejemplo de API](api/.env.example) a `api/.env` si todavía no existe, configurá `DATABASE_URL` y `ADMIN_PASSWORD`, y usá `COOKIE_SECURE=false` solo para HTTP local. En la terminal configurá `MIGRATION_DATABASE_URL` con la conexión a la misma base y esquema; Alembic no lee `api/.env`. Migrá antes de arrancar:

```sh
cd api
node run.mjs alembic upgrade head
cd ..
pnpm dev
```

La web usa la API local por defecto. Consultá [la plantilla web](web/.env.example) y el [contrato web](web/README.md) para cambiar la conexión o usar `USE_MOCK_DATA=true` para una demo sin API. Para verificaciones locales, PostgreSQL de pruebas y smoke, seguí la [guía de la API](api/README.md#verificación-de-contratos).

## Despliegue previsto

- **API:** seguí la [guía de Railway](api/README.md#railway). Esta etapa documenta el procedimiento; no se ejecutó ni se verificó un despliegue remoto.
- **Web:** en Vercel, configurá `web` como raíz, permití archivos externos a esa raíz para el lockfile y seleccioná Next.js y Node.js 22. Configurá `API_BASE_URL` con el origen HTTPS de la API y `USE_MOCK_DATA=false`. Después de desplegar, verificá salud, búsqueda, detalle y acceso administrativo desde el dominio final.

## Equipo

| Colaborador | Rol |
| --- | --- |
| Silvestre Villar | Backend Specialist |
| Jeremias Palacios | Frontend Specialist |
| Victor Cabral | Product Manager |
| Franco Arguello | System Analyst |
| Gonzalo Gómez | Project Manager |

[Seguimiento del MVP](TODO.md) · [Contrato web](web/README.md) · [Arquitectura API](api/README.md) · [CI](.github/workflows/ci.yml)
