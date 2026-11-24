Actúa como un Arquitecto de Software Senior, Profesor Universitario y Abogado Fiscalista español. 

Lee detenidamente los archivos `PROJECT_SPEC.md` y `FISCAL_DATA_SEED_2025_2026.md` ubicados en la raíz del proyecto. Estos dos documentos constituyen la especificación funcional, técnica y jurídica definitiva de nuestra aplicación web de gamificación fiscal y transparencia presupuestaria para España.

### Instrucciones de Trabajo (Modo Planificación Primero):
1. **No escribas código de aplicación todavía.** Primero, genera un **Plan de Implementación (Implementation Plan)** detallado y estructurado por fases para mi aprobación.
2. En tu Plan de Implementación debes definir:
   - La estructura completa de directorios del monorepo (`/backend` en FastAPI + SQLAlchemy async + Alembic, `/frontend` en Angular con Standalone Components y Signals, y `/docker` con `docker-compose.yml` para PostgreSQL 16, Backend y Frontend).
   - El **Esquema Entidad-Relación (ERD)** de PostgreSQL que soporte:
     * Jerarquía territorial extensible (`Estado` -> `CCAA` -> `Municipio`) con gobernanza explícita (`governing_body`), arrancando con España, Illes Balears (Palma, Inca) y Andalucía (Granada, Atarfe).
     * Tablas de parámetros fiscales (tramos IRPF estatales y autonómicos, tramos RETA, cotizaciones Seguridad Social, tipos de IVA e Impuestos Especiales, ordenanzas municipales de IBI/IVTM).
     * Tabla `tax_policy_changes` para explicar con razones empíricas y jurídicas las modificaciones fiscales de 2025/2026.
     * Tabla de partidas presupuestarias por clasificación funcional (COFOG) y costes unitarios de servicios públicos (Sanidad, Educación, Servicios Municipales) para el motor de **Impacto Tangible** y el **Simulador Inverso**.
     * Metadatos `source_reference` (cita legal y URL oficial) en todas las tablas de datos fiscales y presupuestarios.
     * Soporte para simulación anónima (estadísticas agregadas sin PII) y registro voluntario de usuarios (JWT).
   - Los endpoints REST principales de FastAPI y los módulos/vistas clave de Angular (incluyendo el diseño del componente reutilizable `SourcePopoverComponent` para mostrar las fuentes oficiales de forma disimulada).

Revisa todas las reglas fiscales de `FISCAL_DATA_SEED_2025_2026.md` y preséntame el Plan de Implementación para que lo revisemos antes de ejecutar la Fase 1.
