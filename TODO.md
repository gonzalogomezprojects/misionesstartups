# Misiones Startups · Cierre del MVP

El directorio funciona en local con datos ficticios. Para cerrar el MVP, completen la fase 2. La fase 3 habilita el lanzamiento público. Al marcar cada tarea, registren quién la verificó y enlacen la prueba o el cambio.

## Fase 1 · Funciones implementadas

- [x] Inicio, directorio con tarjetas, paginación y navegación a la ficha.
- [x] Búsqueda por nombre, descripción y problema. Filtros por sector, localidad y etapa.
- [x] Ficha con problema, solución, propuesta de valor, público objetivo y enlaces profesionales opcionales.
- [x] Fundadores con roles por startup. Una persona puede participar en varios proyectos.
- [x] Estados de carga, error, búsqueda sin resultados y equipo sin información pública.
- [x] Next.js, FastAPI y PostgreSQL conectados mediante Docker Compose en un monorepo pnpm.
- [x] Seis startups ficticias en local. Se ejecutó el seed dos veces sin aumentar el total.
- [x] Comprobación local de las seis fichas con sitio web y fundadores, búsquedas por `comercios` y `stock` con etapa Semilla, y equipo visible en Selva Digital.
- [x] Pruebas de web y API, lint, tipos y build local. Flujo de CI configurado.

## Fase 2 · Aceptación del MVP

Los responsables son sugeridos. Prueben sobre datos locales siguiendo el [README](README.md).

- [ ] **QA y frontend · Recorrido completo.** Desde inicio, combinar Software, Posadas y Semilla en el directorio. Abrir Selva Digital, consultar sus dos fundadores y comprobar que la misma persona tiene otro rol en Yerba Data. Limpiar filtros y probar una búsqueda sin coincidencias.
- [ ] **Frontend · Accesibilidad y móvil.** Recorrer directorio y ficha con teclado y en celular. Confirmar foco visible, filtros identificables, enlaces utilizables y ausencia de desplazamiento horizontal. Corregir cualquier bloqueo y repetir.
- [ ] **Backend y QA · Privacidad y contacto.** Verificar que el listado y detalle públicos excluyan correos de solicitudes, perfiles sin autorización y solicitudes pendientes. Comprobar que una ficha sin redes ni fundadores se pueda consultar y que los enlaces publicados abran el destino correcto.
- [ ] **Frontend y backend · Errores.** En un entorno aislado, simular una API fuera de servicio y un identificador inexistente. Confirmar error recuperable y página de recurso ausente, sin datos ficticios de respaldo. Evitar que un fallo de vacantes o recomendaciones impida consultar una ficha válida.
- [ ] **Backend · PostgreSQL.** Ejecutar la prueba de integración con `TEST_POSTGRES_URL` en una base desechable o en CI. Adjuntar el resultado sin omisiones. La prueba local anterior se omitió por falta de esa variable.

**Cierre funcional** · Las cinco verificaciones pasan y cualquier integrante puede descubrir una startup, entender qué resuelve, consultar su equipo autorizado y acceder a los canales disponibles.

## Fase 3 · Publicación y entrega al equipo

- [ ] **Responsable del repositorio.** Revisar exclusión de secretos, crear el primer commit y publicar el monorepo en GitHub. Confirmar acceso del equipo y CI en verde.
- [ ] **QA.** Desde un clon limpio, configurar las variables de ejemplo, ejecutar `pnpm run up` y `pnpm run seed` dos veces. Verificar seis startups en una base nueva y persistencia tras reiniciar.
- [ ] **Contenido.** Para el directorio público, validar fichas, autorizaciones y enlaces oficiales con cada equipo. Mantener los ejemplos ficticios en el entorno de demostración.
- [ ] **Infraestructura.** Configurar PostgreSQL y FastAPI en Railway y la web en Vercel. Usar credenciales nuevas, HTTPS, cookies seguras y datos reales. Comprobar salud, directorio, ficha, búsqueda y acceso administrativo desde el dominio final.

## Después del MVP · Sin bloquear el cierre

- [x] **P1** · Proyectos relacionados por sector, solicitudes y moderación.
- [ ] **P1 · Producto y desarrollo.** Permitir editar fichas publicadas y vincular una solicitud con un fundador existente mediante revisión explícita, sin fusionar homónimos.
- [x] **P2** · Vacantes, guardados y estadísticas básicas.
- [ ] **P2 · Producto.** Evaluar mapa, eventos y comparación de proyectos según las necesidades de los usuarios.
