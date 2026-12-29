<p align="center"><img src="docs/assets/silicon-misiones.png" alt="Silicon Misiones" width="370"></p>

# Misiones Startups

Monorepo con pnpm workspaces para el portal Next.js y la API FastAPI en capas. PostgreSQL almacena fichas, fundadores, roles y sesiones de moderación. Python se ejecuta en un entorno virtual o contenedor.

## Inicio local

Se requieren Git, Docker Desktop con contenedores Linux, Node.js 22.23 o superior dentro de la serie 22 y pnpm 11.20.0.

1. Copiá [la plantilla](startups-misiones-web/.env.docker.example) a `startups-misiones-web/.env.docker`. Conservá el archivo si ya existe. Generá dos valores distintos para las variables con el siguiente comando. Guardalos de forma privada.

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
python -m venv startups-misiones-api/.venv
pnpm --filter startups-misiones-api run setup
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

Para desarrollo con recarga, detené Compose y prepará PostgreSQL por separado. Copiá el [ejemplo de API](startups-misiones-api/.env.example) a `.env` dentro de la API y configurá DATABASE_URL y ADMIN_PASSWORD. Ejecutá `pnpm dev`. La web usa la API local por defecto. El [ejemplo web](startups-misiones-web/.env.example) permite configurar la conexión. USE_MOCK_DATA=true habilita la demostración sin API.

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

1. En Railway creá PostgreSQL y un servicio con raíz `/startups-misiones-api`. Configurá DATABASE_URL desde PostgreSQL, ADMIN_PASSWORD privado y COOKIE_SECURE=true. Dejá ALLOW_DEMO_SEED sin configurar. Usá `/api/v1/health` como ruta de salud y generá un dominio HTTPS.
2. En Vercel importá el repositorio con raíz `startups-misiones-web`, permití archivos externos a la raíz para el lockfile y seleccioná Next.js y Node.js 22. Configurá API_BASE_URL con el origen HTTPS de la API y USE_MOCK_DATA=false.
3. Verificá búsqueda, detalle, acceso administrativo y salud desde el dominio web. Conservá una versión anterior y respaldá PostgreSQL antes de migraciones.

## Equipo

| Colaborador | Rol |
| --- | --- |
| Silvestre Villar | Backend Specialist |
| Jeremias Palacios | Frontend Specialist |
| Victor Cabral | Product Manager |
| Franco Arguello | System Analyst |
| Gonzalo Gómez | Project Manager |

[Contrato web](startups-misiones-web/README.md) · [Arquitectura API](startups-misiones-api/README.md)
