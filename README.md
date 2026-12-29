<p align="center"><img src="docs/assets/silicon-misiones.png" alt="Silicon Misiones" width="370"></p>

# Misiones Startups

<p align="center">
  <img src="https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white" alt="Next.js">
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript">
  <img src="https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white" alt="Tailwind CSS">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/pnpm-F69220?style=for-the-badge&logo=pnpm&logoColor=white" alt="pnpm">
</p>

## 🌱 Alcance del producto

Misiones Startups conecta a estudiantes, emprendedores e instituciones con iniciativas tecnológicas de Misiones. El MVP permite explorar el directorio, buscar por problemática, filtrar por sector, localidad y etapa, consultar fundadores autorizados y acceder a canales oficiales. Incluye solicitudes y moderación, además de un portal de vacantes.

## 🎓 Del workshop al portal

Durante el workshop de dos horas el equipo practica Git, integración HTTP, Docker y CI/CD usando datos ficticios. Luego el proyecto servirá como portal del ecosistema emprendedor. Para su lanzamiento público se deberán validar las fichas y autorizaciones, configurar HTTPS y completar la guía de despliegue.

## 🛠️ Tecnologías

| Tecnología | Uso |
| --- | --- |
| Next.js y React | Interfaz y rutas del portal |
| TypeScript y Zod | Tipado y validación de entradas |
| Tailwind CSS y Lucide | Estilos e iconos |
| FastAPI, Python y Pydantic | API HTTP y validación |
| PostgreSQL | Persistencia de fichas y sesiones |
| Docker Compose | Servicios locales conectados |
| pnpm workspaces | Gestión del monorepo |
| GitHub Actions | Verificaciones automáticas |
| Vercel y Railway | Despliegue previsto de web y API |

## 📁 Estructura

```text
├── web/         # Portal Next.js
├── api/         # API FastAPI
├── compose.yaml
├── pnpm-workspace.yaml
└── TODO.md      # Seguimiento del equipo
```

Monorepo con pnpm workspaces para el portal Next.js y la API FastAPI en capas. PostgreSQL almacena fichas, fundadores, roles y sesiones de moderación. Python se ejecuta en un entorno virtual o contenedor.

## Inicio local

### Requisitos

- Git para clonar el proyecto.
- Docker Desktop con motor Linux activo y Docker Compose.
- Node.js 22.23 o superior de la serie 22 y pnpm 11.20.0 para ejecutar los comandos del workspace.
- Python 3.12 solo para desarrollar o probar la API fuera de Docker.

### Comandos desde la raíz

```powershell
git clone https://github.com/gonzalogomezprojects/misionesstartups.git
Set-Location misionesstartups
pnpm install --frozen-lockfile
Copy-Item web/.env.docker.example web/.env.docker
```

Configurá ADMIN_PASSWORD y POSTGRES_PASSWORD en `web/.env.docker` antes de continuar. Usá dos contraseñas aleatorias distintas. Para generar cada valor ejecutá el comando de generación indicado abajo. Conservá tu archivo si ya existe.

```powershell
pnpm run up       # Construye y levanta web, API y PostgreSQL
pnpm run seed     # Carga ejemplos ficticios
pnpm run logs     # Sigue los registros de los servicios
pnpm run down     # Detiene los servicios y conserva los datos
```

Abrí [el portal](http://localhost:3000), [la administración](http://localhost:3000/admin/login) o [Swagger](http://localhost:8000/docs).

Se requieren Git, Docker Desktop con contenedores Linux, Node.js 22.23 o superior dentro de la serie 22 y pnpm 11.20.0.

1. Copiá [la plantilla](web/.env.docker.example) a `web/.env.docker`. Conservá el archivo si ya existe. Generá dos valores distintos para las variables con el siguiente comando. Guardalos de forma privada.

   ```sh
   node -e "console.log(require('node:crypto').randomBytes(32).toString('hex'))"
   ```

2. Levantá los servicios y cargá los datos ficticios.

   ```sh
   pnpm run up
   pnpm run seed
   ```

3. Abrí el [directorio](http://localhost:3000/startups) y la [documentación de la API](http://localhost:8000/docs). Buscá **stock**, filtrá por **Semilla** y abrí Selva Digital. Compará sus fundadores con Yerba Data. Probá **comercios** y el sector **Software**. Los enlaces de los ejemplos son ilustrativos.
4. Ingresá a la [administración](http://localhost:3000/admin/login) con ADMIN_PASSWORD para moderar solicitudes. Solo se publican las aprobadas.
5. Consultá registros con `pnpm run logs` y detené los servicios con `pnpm run down`. El volumen de PostgreSQL se conserva. Cambiar la contraseña del archivo no cambia la de una base existente.

El seed funciona en Compose local y conserva los identificadores existentes. Una base vacía recibe seis startups y seis vacantes ficticias. Evitá ejecutar el seed en producción.

## Desarrollo y verificaciones

Ejecutá `pnpm install --frozen-lockfile`. Con Python 3.12 disponible, prepará el entorno:

```sh
python -m venv api/.venv
pnpm --filter api run setup
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

Para desarrollo con recarga, detené Compose y prepará PostgreSQL por separado. Copiá el [ejemplo de API](api/.env.example) a `.env` dentro de la API y configurá DATABASE_URL y ADMIN_PASSWORD. Ejecutá `pnpm dev`. La web usa la API local por defecto. El [ejemplo web](web/.env.example) permite configurar la conexión. USE_MOCK_DATA=true habilita la demostración sin API.

La [CI](.github/workflows/ci.yml) verifica lint, formato, tipos, pruebas y build. Para probar PostgreSQL localmente, configurá TEST_POSTGRES_URL con una base descartable.

## Workshop de dos horas

| Minutos | Actividad |
| --- | --- |
| 0–15 | Clonar, revisar Git y crear una rama |
| 15–35 | Levantar Compose y ejecutar el seed |
| 35–60 | Seguir la petición desde la web hasta el repositorio de datos |
| 60–80 | Buscar, filtrar y consultar fundadores |
| 80–100 | Modificar, probar, hacer commit y revisar CI |
| 100–120 | Revisar configuración de despliegue |

Prepará imágenes y cuentas de proveedores antes de la clase.

## Despliegue

1. En Railway creá PostgreSQL y un servicio con raíz `/api`. Configurá DATABASE_URL desde PostgreSQL, ADMIN_PASSWORD privado y COOKIE_SECURE=true. Dejá ALLOW_DEMO_SEED sin configurar. Usá `/api/v1/health` como ruta de salud y generá un dominio HTTPS.
2. En Vercel importá el repositorio con raíz `web`, permití archivos externos a la raíz para el lockfile y seleccioná Next.js y Node.js 22. Configurá API_BASE_URL con el origen HTTPS de la API y USE_MOCK_DATA=false.
3. Verificá búsqueda, detalle, acceso administrativo y salud desde el dominio web. Conservá una versión anterior y respaldá PostgreSQL antes de migraciones.

## Equipo

| Colaborador | Rol |
| --- | --- |
| Silvestre Villar | Backend Specialist |
| Jeremias Palacios | Frontend Specialist |
| Victor Cabral | Product Manager |
| Franco Arguello | System Analyst |
| Gonzalo Gómez | Project Manager |

[Contrato web](web/README.md) · [Arquitectura API](api/README.md)
