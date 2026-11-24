# Auditoría Integral del Proyecto CIVITAS y Catálogo de Mejoras Aplicables

**Fecha de auditoría:** 21 de noviembre de 2026  
**Alcance revisado:** Arquitectura completa del monorepo (`/backend`, `/frontend`, `/docker`), modelo de datos PostgreSQL 16, motor jurídico-tributario 2025/2026, seguridad/privacidad RGPD, rendimiento y cumplimiento estricto de **Accesibilidad Web WCAG 2.1 / 2.2 Nivel AA** (y Real Decreto 1112/2018 en España).

---

## 1. Resumen Ejecutivo y Diagnóstico Inicial

El proyecto **CIVITAS** presenta una base de ingeniería sólida, modular y alineada con [PROJECT_SPEC.md](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/PROJECT_SPEC.md) y [FISCAL_DATA_SEED_2025_2026.md](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/FISCAL_DATA_SEED_2025_2026.md):

| Dimensión | Estado Observado | Hallazgos Críticos / Mejoras |
| :--- | :--- | :--- |
| **Motor Fiscal y Rigor Jurídico** | `19/19` tests `unittest` pasando; cálculo con `Decimal` (`ROUND_HALF_UP`); 4 perfiles y 4 municipios operativos. | 5 mejoras de precisión legal-tributaria y formato regional. |
| **Accesibilidad (WCAG 2.1 / 2.2 AA)** | Base semántica correcta (`<header>`, `<nav>`, `<main>`, `<footer>`, `for`/`id`, `:focus-visible`). | **2 incumplimientos reales de contraste (`4.34:1` y `1.48:1`), 1 tamaño de objetivo `< 24px` (`18x18px`) y 8 mejoras ARIA/teclado necesarias para AA completo.** |
| **Base de Datos y Backend FastAPI** | SQLAlchemy 2.0 `async` + Pydantic v2; migración Alembic y seed idempotente ejecutados en PostgreSQL 16. | Condición de carrera en métricas anónimas (`SELECT+UPDATE`), falta de `SELECT 1` en `/health` y validación `EmailStr`. |
| **Seguridad e Infraestructura Docker** | Stack operativo (`civitas-db`, `civitas-backend`, `civitas-frontend`); JWT + hashing robusto; cero PII en métricas. | Falta usuario no-root en backend, cabeceras de seguridad HTTP en Nginx y *rate limiting* en `/auth`. |
| **Frontend Angular 19 y UX** | Standalone Components, Signals, `localStorage` anónimo y `SourcePopoverComponent` con sujeción al *viewport*. | Faltan *lazy loading* en rutas, recálculo automático con *debounce*, y carga de simulaciones desde el historial. |

---

## 2. Auditoría Exhaustiva de Accesibilidad (WCAG 2.1 / 2.2 Nivel AA)

> [!CAUTION]
> **Incumplimientos detectados para Nivel AA:** Aunque el diseño general tiene alto contraste en títulos y botones principales, la medición matemática de la paleta CSS y la inspección de roles ARIA revelan **desviaciones concretas** respecto a **WCAG 2.1 / 2.2 Nivel AA** y el **Real Decreto 1112/2018** sobre accesibilidad de sitios web del sector público.

### 2.1. Auditoría Empírica de Contraste de Color (SC 1.4.3 y SC 1.4.11)

Cálculo exacto de ratio de luminancia relativa sobre los tokens definidos en [styles.scss](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/styles.scss#L1-L20):

| Elemento / Combinación | Primer Plano | Fondo | Ratio Medido | Mínimo WCAG AA | Dictamen |
| :--- | :--- | :--- | :---: | :---: | :--- |
| Texto principal (`--color-text` / `--color-bg`) | `#0f172a` | `#f8fafc` | `17.06:1` | `4.5:1` | **Cumple (AAA)** |
| Primario sobre blanco (`--color-primary` / `--color-surface`) | `#0f2942` | `#ffffff` | `14.83:1` | `4.5:1` | **Cumple (AAA)** |
| Secundario sobre blanco (`--color-text-secondary`) | `#334155` | `#ffffff` | `10.35:1` | `4.5:1` | **Cumple (AAA)** |
| Esmeralda sobre blanco (`.btn--emerald` / valores) | `#0f766e` | `#ffffff` | `5.47:1` | `4.5:1` | **Cumple (AA)** |
| Esmeralda sobre badge desbloqueado (`civic-badges-showcase`) | `#0f766e` | `#f0fdfa` | `5.25:1` | `4.5:1` | **Cumple (AA)** |
| Ámbar sobre blanco / banner (`#78350f` sobre `#fffbeb`) | `#b45309` / `#78350f` | `#ffffff` / `#fffbeb` | `5.02:1` / `8.75:1` | `4.5:1` | **Cumple (AA)** |
| **Texto atenuado (`--color-text-muted`) sobre `--color-surface-subtle`** | **`#64748b`** | **`#f1f5f9`** | **`4.34:1`** | **`4.5:1`** | **INCUMPLE (SC 1.4.3)** |
| **Insignia no desbloqueada (`.badge-card` con `opacity: 0.78`)** | `#64748b` (atenuado) | `#f1f5f9` | `< 3.60:1` | `4.5:1` | **INCUMPLE (SC 1.4.3)** |
| **Bordes de inputs/selects/trigger (`--color-border` sobre `#ffffff`)** | **`#cbd5e1`** | **`#ffffff`** | **`1.48:1`** | **`3.0:1`** | **INCUMPLE (SC 1.4.11)** |

#### Archivos afectados y corrección aplicable:
1. **[styles.scss](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/styles.scss#L15-L18):**
   - Sustituir `--color-text-muted: #64748b` por **`#475569`** (alcanza **`6.92:1`** sobre `#f1f5f9`, **`7.24:1`** sobre `#f8fafc` y **`7.58:1`** sobre `#ffffff`).
   - Mantener `--color-border: #cbd5e1` solo para divisores decorativos de tarjetas y crear **`--color-border-control: #64748b`** (**`4.76:1`** sobre blanco, superando el `3.0:1` exigido por **WCAG 2.1 SC 1.4.11 *Non-text Contrast***) aplicándolo a `.field-control`, `<select>`, `<input>`, `.btn--ghost` y `.source-trigger`.
2. **[civic-badges-showcase.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/gamification/components/civic-badges-showcase/civic-badges-showcase.component.ts#L38-L50):**
   - Eliminar `opacity: 0.78;` en `.badge-card` (reduce artificialmente el contraste de todo el texto de la tarjeta bloqueada). Diferenciar el estado "En progreso" únicamente mediante borde discontinuo (`--color-border-control`) y fondo neutro `--color-surface-subtle`.

---

### 2.2. Tamaño Mínimo de Objetivo Táctil y Puntero (WCAG 2.2 SC 2.5.8)

- **Hallazgo:** En [source-popover.component.scss](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/shared/components/source-popover/source-popover.component.scss#L13-L14), el botón `.source-trigger` (`ⓘ`) tiene `width: 18px; height: 18px;`, lo que incumple **WCAG 2.2 SC 2.5.8 (*Target Size Minimum*, 24×24 CSS px)** para usuarios con movilidad reducida o pantallas táctiles. El botón `.source-popover__close` (`×`) también carece de tamaño mínimo garantizado de `24×24px`.
- **Mejora aplicable (sin alterar la micro-UX discreta):**
  - Mantener el círculo visual de `18×18px` mediante un pseudo-elemento expandido invisible `::after { content: ''; position: absolute; inset: -4px; }` (resultando un área de impacto de **`26×26px`**) o elevar el botón a `24×24px` con icono visual `18×18px` centrado.
  - Fijar `min-width: 28px; min-height: 28px;` en `.source-popover__close` y en `.close-btn` de [auth-modal.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/auth/auth-modal.component.ts#L88).

---

### 2.3. Semántica ARIA, Navegación por Teclado y Lectores de Pantalla

| Criterio WCAG 2.1/2.2 | Ubicación Exacta | Deficiencia Observada | Mejora Concreta Aplicable |
| :--- | :--- | :--- | :--- |
| **SC 2.4.1** (*Bypass Blocks*) | [app.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/app.component.ts#L12-L15) | No existe enlace de salto antes del `<header>` para evitar tabular por todos los enlaces de navegación en cada vista. | Añadir `<a class="skip-link" href="#main-content">Saltar al contenido principal</a>` (visible al recibir `:focus`) y `<main id="main-content" tabindex="-1">`. |
| **SC 4.1.2** (*Name, Role, Value*) | [territory-profile-selector.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/simulator/components/territory-profile-selector/territory-profile-selector.component.ts#L66-L77) | El contenedor tiene `role="radiogroup"`, pero los `<button>` hijos carecen de `role="radio"` y `[attr.aria-checked]`. | Añadir `role="radio"`, `[attr.aria-checked]="state.simulationInput().taxpayer_profile === p.id"` y soporte de flechas (`ArrowRight`/`ArrowLeft`) para el patrón WAI-ARIA Radio Group. |
| **SC 4.1.2** (*Tabs ARIA*) | [cofog-distribution-chart.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/gamification/components/cofog-distribution-chart/cofog-distribution-chart.component.ts#L15-L22) y [auth-modal.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/auth/auth-modal.component.ts#L26-L29) | `.tabs` usa `role="tablist"` pero los botones no tienen `role="tab"` ni `[attr.aria-selected]`; el panel de barras no tiene `role="tabpanel"`. En `auth-modal`, ni siquiera existe `role="tablist"`. | Implementar `role="tablist"`, `role="tab"`, `[attr.aria-selected]`, `aria-controls` y `role="tabpanel"` con `aria-labelledby` en ambos componentes. |
| **SC 1.3.1** (*Info & Relationships*) | [cofog-distribution-chart.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/gamification/components/cofog-distribution-chart/cofog-distribution-chart.component.ts#L35-L37) y [civic-badges-showcase.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/gamification/components/civic-badges-showcase/civic-badges-showcase.component.ts#L26-L28) | Las barras visuales `.bar-track` y `.progress-bar` son `<div>` mudos para lectores de pantalla. | Añadir `role="progressbar"`, `aria-valuemin="0"`, `aria-valuemax="100"`, `[attr.aria-valuenow]` y `[attr.aria-label]` descriptivo. |
| **SC 2.1.2 / 2.4.3** (*Focus Trap & Order*) | [auth-modal.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/auth/auth-modal.component.ts#L13-L18) | El diálogo modal (`role="dialog" aria-modal="true"`) no mueve el foco al abrir, no atrapa `Tab`/`Shift+Tab`, no se cierra con `Escape` y no tiene `aria-labelledby`. | Añadir `id="auth-modal-title"` + `[attr.aria-labelledby]="'auth-modal-title'"`, `@HostListener('document:keydown.escape')`, trampa de foco con `cdkTrapFocus` (o directiva propia) y restauración del foco al botón que abrió el modal. |
| **SC 1.4.13** (*Content on Hover/Focus*) | [source-popover.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/shared/components/source-popover/source-popover.component.ts#L16-L48) | El diálogo carece de `aria-labelledby` y al salir con `Tab` desde el enlace oficial hacia fuera del popover, este permanece abierto porque no hay manejador `(focusout)`. | Añadir `id` único por instancia para `aria-labelledby`, y gestionar `(focusout)` verificando `relatedTarget` (`!hostRef.nativeElement.contains(event.relatedTarget)`) para cerrar al abandonar el componente con teclado. |
| **SC 4.1.3** (*Status Messages*) | [tax-breakdown-summary.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/simulator/components/tax-breakdown-summary/tax-breakdown-summary.component.ts#L15-L26) y [public-vs-private-receipt.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/inverse-simulator/components/public-vs-private-receipt/public-vs-private-receipt.component.ts#L11-L32) | Al recalcular la simulación o cambiar el uso familiar, el total actualizado no se anuncia mediante región viva. | Incorporar un contenedor `<div aria-live="polite" aria-atomic="true">` (o un `.sr-only` de resumen dinámico) que anuncie el nuevo total anual y la actualización completada. |
| **SC 2.3.3 / Preferencias SO** | [styles.scss](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/styles.scss) y [source-popover.component.scss](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/shared/components/source-popover/source-popover.component.scss#L127-L130) | No se respetan las preferencias del sistema operativo para reducir animaciones ni el contorno global en `<input>` / `<select>`. | Añadir `@media (prefers-reduced-motion: reduce)` anulando `animation` y `transition`, y un `:focus-visible` global de alto contraste (`outline: 3px solid #2563eb; outline-offset: 2px`) para todos los controles nativos (`input`, `select`, `a`, `button`). |

---

## 3. Auditoría Jurídico-Tributaria y Precisión del Motor Fiscal

Desde la perspectiva del Derecho Tributario español vigente para el ejercicio **2025/2026**:

### 3.1. Mínimos Personales y Familiares con Competencia Normativa Autonómica (Art. 46.1.a Ley 22/2009)
- **Situación actual:** En [irpf_calculator.py](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/backend/app/services/tax_engine/irpf_calculator.py#L132-L190), `calculate_personal_and_family_minimum` aplica el mismo importe `personal_minimum` (el mínimo estatal del Art. 57-58 LIRPF: `5.550 €`) tanto sobre `state_brackets` como sobre `autonomous_brackets`.
- **Mejora aplicable:** Bajo la Ley 22/2009, las Comunidades Autónomas pueden aprobar incrementos de hasta el ±10% sobre el mínimo personal y familiar en el gravamen autonómico (como regula Illes Balears en el D.Leg. 1/2014). Añadir soporte en `irpf_calculator.py` para consultar parámetros específicos de la CCAA (`autonomous_irpf_params`, con *fallback* a los estatales) hace que la cuota autonómica refleje con total exactitud jurídica las especialidades territoriales.

### 3.2. Parametrización Exacta de la Reducción por Rendimientos del Trabajo (Art. 20 LIRPF / RDL 2/2026)
- **Situación actual:** En [irpf_calculator.py](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/backend/app/services/tax_engine/irpf_calculator.py#L68-L75), se realiza una interpolación lineal continua entre `14.852 €` y `19.747,50 €`. En la redacción vigente del Art. 20.1 LIRPF tras las sucesivas modificaciones (y RDL 2/2026), existen sub-tramos con pendientes diferenciadas alrededor del umbral intermedio para suavizar los tipos marginales efectivos cerca del SMI.
- **Mejora aplicable:** Soportar un array ordenado de sub-tramos lineales en `rule_metadata["segments"]` dentro de `irpf_parameters` manteniendo la arquitectura *Source-First* sin lógica hardcodeada.

### 3.3. Base Imponible de IVA sobre Impuestos Especiales (Art. 78.Dos.4.º Ley 37/1992)
- **Situación actual:** En [indirect_tax_calculator.py](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/backend/app/services/tax_engine/indirect_tax_calculator.py#L52-L57), el Impuesto Especial sobre la Electricidad (`5,11269632%`) se extrae dividiendo la factura eléctrica total por `1.21` (`elec_base = electricity_bill / 1.21`).
- **Observación jurídica:** Conforme al Art. 78.Dos.4.º de la Ley del IVA, los Impuestos Especiales forman parte de la base imponible del propio IVA ("impuesto sobre el impuesto"), por lo que la base antes de IVA e IEE es `electricity_bill / ((1 + 0.21) * (1 + 0.0511269632))`, y el IVA eléctrico va separado o incluido en el slider general de IVA 21%.
- **Mejora aplicable:** Clarificar en la UI de [hybrid-consumption-sliders.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/simulator/components/hybrid-consumption-sliders/hybrid-consumption-sliders.component.ts#L37-L116) si el slider de consumo IVA 21% excluye electricidad y carburantes (o calcular automáticamente el IVA implícito de luz y carburante si el usuario prefiere introducir el gasto bruto de su recibo).

### 3.4. Elección de Base dentro del Tramo RETA (Art. 308 TRLGSS / RDL 13/2022)
- **Situación actual:** En [ss_calculator.py](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/backend/app/services/tax_engine/ss_calculator.py#L94-L95), el autónomo siempre cotiza por la **base mínima** (`min_monthly_quota_eur`) de su tramo.
- **Mejora aplicable:** Permitir opcionalmente al usuario autónomo elegir en el formulario un selector entre `Base mínima del tramo` (por defecto), `Base media` o `Base máxima del tramo` (`max_contribution_base`), permitiendo simular cómo aumenta tanto su deducción en IRPF como su contribución a la Seguridad Social.

### 3.5. Formato Numérico Español en `verdict_summary` del Backend
- **Hallazgo:** En [inverse_engine.py](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/backend/app/services/inverse_engine.py#L86-L96), la cadena textual `verdict_summary` usa formato Python `{taxes_paid:,.2f}`, produciendo en vivo `"5,800.00 €/año"` (separador de miles inglés `,` y decimal `.`), mientras que los importes en Angular usan formato español `"5.800,00 €"`.
- **Mejora aplicable:** Crear un helper `format_es_eur(amount: Decimal) -> str` en `money.py` para emitir `"5.800,00 €"` de manera consistente en toda la API.

---

## 4. Auditoría de Base de Datos (PostgreSQL 16), Concurrencia y Backend FastAPI

### 4.1. Condición de Carrera en `record_anonymous_metric`
- **Hallazgo:** En [user_simulation_repository.py](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/backend/app/repositories/user_simulation_repository.py#L54-L88), `record_anonymous_metric` ejecuta un `SELECT` seguido de un `INSERT` o `UPDATE` calculado en memoria Python. Bajo peticiones concurrentes simultáneas para un mismo municipio/tramo, dos transacciones pueden leer `simulations_count = N` y sobrescribir la media o provocar `UniqueViolationError` (silenciado por `except Exception: await self.session.rollback()`).
- **Mejora aplicable:** Utilizar un `UPSERT` atómico nativo de PostgreSQL (`sqlalchemy.dialects.postgresql.insert(...).on_conflict_do_update(...)`) calculando la nueva media ponderada directamente en SQL:
  ```sql
  avg_total_tax_eur = ((excluded.avg_total_tax_eur) + (anonymous_aggregated_metrics.avg_total_tax_eur * anonymous_aggregated_metrics.simulations_count)) / (anonymous_aggregated_metrics.simulations_count + 1)
  ```

### 4.2. Healthcheck Profundo de Conectividad Real a PostgreSQL
- **Hallazgo:** En [main.py](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/backend/app/main.py#L46-L49), `GET /health` devuelve un diccionario estático sin verificar si PostgreSQL 16 responde.
- **Mejora aplicable:** Inyectar `AsyncSession` y ejecutar `await session.execute(text("SELECT 1"))`, devolviendo `503 Service Unavailable` si la base de datos no está disponible (clave para orquestadores y balanceadores).

### 4.3. Índices Adicionales y Tests de Integración de API (`TestClient` / `httpx`)
- **Hallazgo:** La suite actual en [backend/tests/](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/backend/tests/__init__.py) valida con `19/19` tests unitarios la lógica pura de cálculo, pero no ejecuta tests automatizados sobre los routers FastAPI (`TestClient` / `AsyncClient`), los esquemas Pydantic v2 ni el flujo JWT de registro/login.
- **Mejora aplicable:** Añadir `backend/tests/test_api_routes.py` usando `httpx.AsyncClient` para verificar códigos HTTP, validación Pydantic (rechazo de valores negativos, perfiles inválidos) y flujo completo de autenticación JWT.

---

## 5. Auditoría de Seguridad, Privacidad (RGPD) e Infraestructura Docker

### 5.1. Contenedor Backend Ejecutándose como `root`
- **Hallazgo:** [backend.Dockerfile](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/docker/backend.Dockerfile#L1-L18) no crea ni cambia a un usuario sin privilegios (`USER`), ejecutando Uvicorn como `root`. Además mantiene `build-essential` en la imagen final.
- **Mejora aplicable:** Adoptar compilación multi-etapa o limpiar herramientas de compilación tras `pip install`, y añadir `RUN useradd -m -u 10001 civitas && USER civitas`.

### 5.2. Cabeceras de Seguridad HTTP y Compresión en Nginx
- **Hallazgo:** [default.conf](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/docker/nginx/default.conf#L1-L23) no configura compresión `gzip` ni cabeceras de defensa en profundidad.
- **Mejora aplicable:** Añadir `gzip on;` (para JS/CSS/JSON) y cabeceras:
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Permissions-Policy: geolocation=(), microphone=(), camera=()`
  - `Content-Security-Policy` restringiendo scripts/estilos a `'self'` (adaptado a los estilos encapsulados de Angular).

### 5.3. Endurecimiento de Autenticación JWT y Secreto por Defecto
- **Hallazgo:**
  1. [config.py](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/backend/app/core/config.py#L22) y [.env.example](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/.env.example#L8) usan un `jwt_secret_key` por defecto predecible si no se sobreescribe en producción.
  2. [auth.py](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/backend/app/schemas/auth.py#L12) valida `email: str` sin usar `EmailStr` de Pydantic, y los endpoints `/api/v1/auth/login` y `/register` no tienen limitación de peticiones (*rate limiting*) frente a fuerza bruta.
- **Mejora aplicable:** Usar `EmailStr`, añadir validación de arranque que emita advertencia/error si se detecta el secreto por defecto fuera de desarrollo, y aplicar *rate limiting* (p. ej. `slowapi` o límite por IP en Nginx `limit_req_zone` para `/api/v1/auth/`).

---

## 6. Auditoría de Frontend Angular 19 (Signals, UX y Rendimiento)

1. **Recálculo Reactivo Automático con Debounce (`300ms`):**
   - Actualmente en [income-form.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/simulator/components/income-form/income-form.component.ts) y [hybrid-consumption-sliders.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/simulator/components/hybrid-consumption-sliders/hybrid-consumption-sliders.component.ts#L171-L179), mover un slider o cambiar el salario actualiza el Signal `simulationInput`, pero **no** actualiza los resultados hasta pulsar manualmente el botón `"Calcular mi aportación e Impacto Tangible"`.
   - **Mejora:** Suscribir un `Subject` con `debounceTime(300)` (o `rxResource` de Angular 19) en `SimulationStateService` para que los importes y las tarjetas respondan fluidamente en tiempo real, manteniendo el botón para confirmación explícita o accesibilidad.
2. **Carga Diferida (*Lazy Loading*) de Rutas:**
   - [app.routes.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/app.routes.ts#L7-L14) importa síncronamente los 4 componentes de página en el bundle inicial. Cambiar a `loadComponent: () => import(...).then(m => m.Component)` reducirá el tamaño inicial de descarga.
3. **Interactividad del Historial Guardado y Comparador:**
   - En [auth-modal.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/auth/auth-modal.component.ts#L54-L62), el historial lista las simulaciones guardadas pero no permite hacer clic para restaurarlas en el simulador activo ni comparar dos escenarios lado a lado (como contempla [PROJECT_SPEC.md](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/PROJECT_SPEC.md#L17)).
4. **Feedback Visual al Guardar Simulación:**
   - En [tax-breakdown-summary.component.ts](file:///Users/cristinalopezmontalvo/Documents/workspace_GitHub_Desktop/civitas/frontend/src/app/features/simulator/components/tax-breakdown-summary/tax-breakdown-summary.component.ts#L121-L125), `saveToAccount()` se suscribe sin mostrar confirmación visual ("Simulación guardada en tu historial") ni estado de carga/error.

---

## 7. Hoja de Ruta Priorizada de Mejoras

| Prioridad | Categoría | Mejora | Impacto | Esfuerzo |
| :---: | :--- | :--- | :---: | :---: |
| **P0** | **Accesibilidad AA** | Corregir contraste `--color-text-muted` (`#475569`), `--color-border-control` (`#64748b`), quitar `opacity: 0.78` y ampliar área táctil de `ⓘ` a `>= 24×24px`. | Crítico (Cumplimiento legal AA) | Bajo |
| **P0** | **Accesibilidad AA** | Añadir *skip link*, `role="radio"`/`aria-checked`, `role="tab"`/`tabpanel`, `role="progressbar"`, *focus trap* + `Escape` en modal, `aria-live="polite"` y `prefers-reduced-motion`. | Crítico (Lectores de pantalla y teclado) | Medio |
| **P1** | **Backend / BD** | Hacer atómico `record_anonymous_metric` con `ON CONFLICT DO UPDATE` en PostgreSQL y añadir `SELECT 1` en `/health`. | Alto (Integridad bajo concurrencia) | Bajo |
| **P1** | **Fiscal / UX** | Formato numérico español (`es-ES`) en `inverse_engine.py` y desglose claro de IVA sobre energía/carburantes. | Alto (Coherencia pedagógica) | Bajo |
| **P1** | **Seguridad / Docker** | Usuario no-root en `backend.Dockerfile`, cabeceras CSP/XFO/nosniff + gzip en Nginx y `EmailStr` + rate limit en `/auth`. | Alto (Seguridad producción) | Bajo-Medio |
| **P2** | **UX / Angular** | Recálculo automático con *debounce* `300ms`, *lazy loading* en rutas, botón "Cargar escenario" en historial y confirmación al guardar. | Medio-Alto (Experiencia de usuario) | Medio |
| **P2** | **Motor Fiscal** | Sobrecarga autonómica de mínimos personales/familiares y selector de base mínima/media/máxima en tramos RETA. | Medio (Completitud jurídica) | Medio |
