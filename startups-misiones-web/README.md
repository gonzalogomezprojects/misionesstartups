# Web de Misiones Startups

Portal Next.js con TypeScript. Consultá la [guía raíz](../README.md) para configurar Docker, ejecutar pruebas y desplegar.

## Organización

- `src/app` contiene rutas y páginas del directorio, vacantes y administración.
- `src/components` reúne componentes reutilizables.
- `src/lib/api` centraliza el cliente HTTP y el adaptador de demostración.
- `src/lib/validation` valida entradas con Zod.
- `src/types` define los tipos compartidos por la interfaz.

El navegador usa un proxy del mismo origen con rutas permitidas. El servidor consulta API_BASE_URL. Las acciones administrativas requieren una sesión verificada por FastAPI.

## Directorio

La API admite búsqueda por q y filtros city, category y stage. Las fichas muestran información pública autorizada y el rol de cada fundador. Los correos de contacto de las solicitudes quedan reservados para moderación.

USE_MOCK_DATA=true habilita una demostración sin API. Para integración y producción usá false.
