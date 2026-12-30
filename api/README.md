# API de Misiones Startups

Monolito FastAPI con PostgreSQL. Para levantar el workshop con Docker o preparar `api/.venv`, empezá por la [guía raíz](../README.md#inicio-local-con-docker).

## Estructura y responsabilidades

```text
api/
├── app/
│   ├── main.py           # Ensambla FastAPI, registra routers y libera el motor al apagar
│   ├── config.py         # Configuración de la API y de Alembic
│   ├── db.py             # Motor y fábrica de sesiones; no crea tablas
│   ├── dependencies.py   # Inyecta servicios, sesión, autorización y paginación
│   ├── utils/            # Utilidades compartidas, como la normalización de búsquedas
│   ├── routers/          # Contrato HTTP: directorio, moderación, autenticación y cookies
│   ├── schemas/          # Validación y contratos Pydantic
│   ├── services/         # Reglas de negocio y proyecciones de respuestas
│   ├── repositories/    # Consultas y persistencia por dominio; no hacen commit
│   └── models/           # Tablas y relaciones SQLAlchemy
├── migrations/
│   ├── env.py            # Conecta Alembic con Base.metadata
│   └── versions/         # Revisiones del esquema y migraciones de datos
├── scripts/seed.py       # Datos ficticios exclusivamente para Compose local
├── tests/                # Pruebas y smoke de integración web/API
├── alembic.ini
├── Dockerfile
└── run.mjs               # Ejecuta módulos Python usando .venv si está disponible
```

En `app/schemas/`, `auth.py` define el login; `startups.py`, fichas y fundadores (solicitados o públicos); `jobs.py`, vacantes; `submissions.py`, solicitudes de startup o vacante discriminadas por `type` y su contacto privado; `common.py`, tipos y validaciones compartidos. Estos contratos Pydantic son distintos de los modelos ORM en `app/models/`.

## Recorrido de una petición

`Router → dependencia → servicio → repositorio → PostgreSQL`

1. Para `POST /api/v1/admin/submissions/{id}/approve`, el router de moderación recibe la petición y las dependencias de FastAPI verifican la sesión de administración y construyen el servicio. Ambos comparten una sesión SQLAlchemy de la petición.
2. `ModerationService.decide()` pide a `SubmissionRepository.lock_for_review()` que lea la solicitud. En PostgreSQL, el repositorio ejecuta `SELECT FOR UPDATE` y bloquea esa fila hasta el fin de la transacción.
3. El servicio comprueba que el estado siga pendiente. Al aprobar, actualiza el estado y la fecha de publicación y, para una startup, genera el slug y vincula a los fundadores autorizados. Si llega otro revisor a la vez, espera el bloqueo; si el primero confirma, el segundo lee el estado actualizado y recibe `409`.
4. Al cerrar `get_session()`, la dependencia hace `commit` antes de enviar la respuesta si todo salió bien, o `rollback` si falla. Los cambios de la aprobación se confirman como una unidad; ni el servicio ni el repositorio controlan el `commit`.

## Configuración

`app/config.py` carga la configuración con Pydantic Settings. Copiá
`.env.example` a `api/.env` para desarrollo local; las variables del proceso
(Compose, CI o terminal) tienen prioridad, incluso si contienen un valor vacío.
`DATABASE_URL` acepta URLs y cadenas de conexión de PostgreSQL, o una ruta
`sqlite:///` para pruebas. Si está vacía o ausente, se usa `DATABASE_PATH` si
está configurada. Si no se configuró ninguna de las dos, el valor por defecto
es `postgresql://localhost:5432/startups`.

`ADMIN_PASSWORD` vacía o con menos de 16 caracteres deshabilita la administración.
La cookie es segura por defecto; solo `COOKIE_SECURE=false` (sin distinguir
mayúsculas) la desactiva, para HTTP local. La contraseña y la URL se enmascaran
al representar la configuración y los errores de validación no imprimen sus valores.
El seed no carga `api/.env`: requiere `ALLOW_DEMO_SEED=true` en el proceso y el
host `postgres` de Compose. No actives esa variable fuera del entorno local.

## Migraciones del esquema relacional

Alembic es responsable del esquema: la API no ejecuta DDL al arrancar. La CLI solo admite PostgreSQL en modo online y requiere `MIGRATION_DATABASE_URL` en el entorno del proceso: no lee `api/.env` ni usa `DATABASE_URL` como alternativa. En ejecución normal, ambas variables deben apuntar a la misma base y al mismo esquema.

- [`0001`](migrations/versions/0001_initial_relational_schema.py) crea ocho tablas e índices. Rechaza un esquema legado no vacío y sin versionar; para conservar el volumen anterior, seguí la [ruta de proyecto nuevo en Compose](../README.md#si-ya-tenés-un-volumen-legado).
- [`0002`](migrations/versions/0002_persisted_normalization.py) agrega y rellena columnas normalizadas para búsqueda, sobre `0001` y sin modificar los campos originales. Para actualizar una instalación que todavía usa `0001`, aplicá las precauciones de [despliegue](#railway).

### Añadir un modelo y una revisión

1. Prepará un **PostgreSQL 17 local y descartable**. Configurá `MIGRATION_DATABASE_URL` para ese entorno; verificá la base y el esquema antes de ejecutar comandos. Desde `api/`, antes de generar la nueva revisión, corré `node run.mjs alembic upgrade head` para que el esquema quede al día con las revisiones existentes (`0002` en esta etapa). No generes contra un esquema vacío, legado o de producción.
2. Añadí o modificá el modelo SQLAlchemy en `app/models/` usando el `Base` común. Si agregás un módulo, importá el nuevo modelo en `app/models/__init__.py` para que su tabla se registre en `Base.metadata`. Si cambia el contrato HTTP, actualizá también el esquema Pydantic del dominio y sus pruebas.
3. Desde `api/`, generá un borrador: `node run.mjs alembic revision --autogenerate -m "describe el cambio"`. Revisá manualmente el archivo de `migrations/versions/`: comprobá `down_revision`, tipos, nulabilidad, valores por defecto, índices y restricciones; revisá con especial cuidado los `DROP`. Alembic puede interpretar renombres como altas y bajas y no escribe los backfills por vos. Ajustá `upgrade()` y revisá qué datos perdería `downgrade()` antes de aplicar nada.
4. En la base descartable, aplicá y comprobá:

   ```sh
   node run.mjs alembic upgrade head
   node run.mjs alembic check
   ```

   `check` detecta diferencias autogenerables entre esquema y modelos; no valida los datos ni reemplaza las pruebas. Probá el `upgrade` con datos representativos si hay un backfill. Si necesitás ensayar el camino inverso, ejecutá `node run.mjs alembic downgrade -1` **solo en un entorno descartable** y volvé a correr `upgrade head` y `check`. No uses `downgrade` como plan de recuperación en producción.

### Invariantes del modelo

`Submission` usa dos FKs opcionales y un `CHECK` para exigir exactamente un
destino cuyo ID coincida con el de la solicitud. `StartupFounder` representa
la relación muchos a muchos y guarda el rol; `StartupFounderRequest` conserva
tal como se presentó el perfil con consentimiento. `JobTechnology` conserva
orden y duplicados usando la posición. Que una startup esté aprobada al
recibir una vacante es una regla del servicio, no una propiedad de la FK.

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

Los listados aplican filtros y orden en SQL. Una consulta `COUNT(*)` usa los
mismos filtros, antes de `LIMIT/OFFSET`, para conservar `total` incluso al
pedir una página vacía. Los detalles buscan por slug o ID exacto, `sectors`
usa `DISTINCT` y `active_jobs` se calcula con un conteo SQL de vacantes
aprobadas. Las colecciones se cargan en bloque solo para la página devuelta.
Las sesiones usan cookies HttpOnly y tokens almacenados como resúmenes con clave.

### Búsqueda e índices

Se guardan columnas `*_folded` con la normalización Unicode original de
Python: NFD, `casefold()` y eliminación de marcas combinantes. La migración
`0002` rellena las filas existentes y los listeners del ORM las actualizan al
escribir. Las escrituras directas que omitan el ORM deben actualizar también
esas columnas. PostgreSQL usa `strpos` (SQLite usa `instr`), por lo que `%`,
`_` y `\` son caracteres literales. Las tecnologías se concatenan por posición,
con duplicados. Los nombres normalizados y los sectores se ordenan sin
reglas locales de colación; los empates conservan `created_at DESC, id`.

Con `EXPLAIN (ANALYZE, BUFFERS)` en PostgreSQL 17.12, sobre una muestra
ficticia de 10.000 startups y 20.000 vacantes, los detalles usaron
`uq_startups_slug` y `pk_jobs`. La cola filtrada usó
`ix_submissions_review_queue`; el conteo de vacantes por startup usó
`ix_jobs_startup_id`. La búsqueda textual conserva un escaneo compatible con
la coincidencia de subcadenas. Un índice provisional de sector redujo los
bloques del `COUNT` de 537 a 414 para un sector sintético poco frecuente;
no se incorporó sin evidencia de un patrón de uso que lo justifique.
La paginación conserva `OFFSET`: las páginas profundas no tienen coste constante.

## Verificación de contratos

`pnpm --filter api test` ejecuta las pruebas HTTP y del seed. Las pruebas
preparan el esquema ejecutando Alembic explícitamente antes de usar la API,
tanto en SQLite como en PostgreSQL. Para migrar con una conexión de prueba,
pasala en `Config.attributes["connection"]` al invocar Alembic; la prueba
conserva el control de esa conexión. Para incluir la integración y la
moderación concurrente en PostgreSQL, configurá `TEST_POSTGRES_URL` con una
base descartable. Cada prueba PostgreSQL crea y elimina un esquema propio.
Sin esa variable, pytest informa las omisiones.

Para el smoke manual, con las dependencias de la [guía local](../README.md#desarrollo-sin-compose-venv-y-pnpm) instaladas, ejecutá desde la raíz:

```sh
pnpm build
cd api
node run.mjs tests.smoke_web
```

Comprueba la portada, el directorio, el proxy y la moderación sin mocks. Sin `SMOKE_POSTGRES_URL` usa un archivo SQLite temporal; si la configurás, debe apuntar a una **base PostgreSQL vacía y descartable**, porque el smoke deja datos. No forma parte de `pnpm test`. Sigue pendiente la advertencia de deprecación de Starlette por el uso de `httpx` en `TestClient`.

## CI

[GitHub Actions](../.github/workflows/ci.yml) se ejecuta en `push` y `pull_request` con Node 22, Python 3.12 y un servicio PostgreSQL 17. Instala con el lockfile y ejecuta `pip check`, `pnpm lint` (incluido el formato Ruff), `pnpm typecheck`, `pnpm test`, `pnpm build` y el build Docker de la API. Después del build web ejecuta el smoke sin mocks contra el PostgreSQL descartable del job; las pruebas anteriores usan esquemas propios y los limpian. El despliegue no forma parte del workflow.

## Railway

Procedimiento previsto; **no se ejecutó ni se verificó un despliegue remoto en esta etapa**.

1. En el mismo proyecto y entorno de Railway, creá un PostgreSQL 17 con volumen persistente y un servicio para la API. Configurá **Root Directory** en `/api` para que Railway construya con [`api/Dockerfile`](Dockerfile). Conservá su comando de inicio: Uvicorn escucha en `0.0.0.0` y usa el `PORT` que inyecta Railway.
2. En Variables del servicio API, configurá `ADMIN_PASSWORD` como secreto con al menos 16 caracteres y `COOKIE_SECURE=true`. Dejá `ALLOW_DEMO_SEED` sin configurar y no ejecutes el seed. Usá estas referencias si el servicio de base se llama `Postgres`; si tiene otro nombre, ajustá ambas referencias. Las dos deben apuntar al **mismo PostgreSQL privado**, no a una URL pública:

   ```dotenv
   DATABASE_URL=${{Postgres.DATABASE_URL}}
   MIGRATION_DATABASE_URL=${{Postgres.DATABASE_URL}}
   ```

3. Configurá el [**Pre-deploy Command** de Railway](https://docs.railway.com/guides/pre-deploy-command) con `python -m alembic upgrade head`. Corre en un contenedor separado, con las variables y la red privada; no depende de un volumen montado en la API. Si falla, bloquea el despliegue. Antes de habilitar el despliegue sobre una base existente, respaldala. Si la instalación está en `0001`, detené o pausá **todos** los escritores de esa versión (API anterior y otros procesos) antes de aplicar `0002`; mantené las escrituras pausadas hasta que la nueva versión esté activa. La versión anterior no mantiene las columnas normalizadas, así que no basta con ejecutar el comando de pre-deploy mientras sigue escribiendo.
4. Configurá **Healthcheck Path** en `/api/v1/health` y generá un dominio HTTPS para la API. Antes de habilitar acceso público, aplicá límites de intentos a `POST /api/v1/admin/login` en el ingreso de la API o restringí el acceso directo; limitar solo el proxy de Next.js no cubre la API pública. Después del despliegue, verificá salud, directorio y moderación desde la web con HTTPS.

Cambiar la contraseña administrativa invalida las sesiones existentes.
