# PROJECT_SPEC.md — Plataforma de Gamificación y Transparencia Fiscal (España)

## 1. Visión y Objetivo del Proyecto
Desarrollar una aplicación web interactiva orientada al territorio español cuyo propósito es **gamificar la comprensión y el pago de impuestos**, permitiendo a cualquier contribuyente visualizar de forma tangible, empírica y transparente qué servicios públicos financia con su aportación individual. 

El objetivo pedagógico y social es transformar la percepción negativa hacia la fiscalidad ("el Estado me roba") en una comprensión cívica basada en datos verificables ("pagar impuestos importa porque financia servicios concretos que utilizo y sostienen el bienestar colectivo"), asegurando que **todo ciudadano** (incluidos estudiantes, desempleados, pensionistas, autónomos y asalariados) compruebe que aporta al sistema mediante impuestos directos e indirectos.

---

## 2. Stack Tecnológico y Arquitectura
* **Frontend:** Angular (última versión estable con TypeScript, arquitectura *Standalone Components*, Signals para gestión de estado reactivo y diseño responsive/minimalista).
* **Backend:** Python 3.12+ con **FastAPI** (arquitectura limpia por capas: `routers`, `schemas`, `services/tax_engine`, `models`, `repositories`), validación con Pydantic v2 y SQLAlchemy 2.0 (async) + Alembic.
* **Base de Datos:** PostgreSQL 16.
* **Infraestructura Local:** Docker y `docker-compose.yml` orquestando los servicios `db` (PostgreSQL), `backend` (FastAPI) y `frontend` (Angular).
* **Autenticación y Privacidad (RGPD):**
  * **Modo Anónimo por defecto:** Simulación sin registro obligatorio; los resultados se almacenan en `localStorage` del cliente y en PostgreSQL solo se registran métricas agregadas anonimizadas.
  * **Cuenta Voluntaria (JWT):** Registro opcional mediante email y contraseña (`bcrypt` + JWT) para guardar historial de simulaciones, comparar ejercicios fiscales y conservar hitos/logros desbloqueados.

---

## 3. Alcance Fiscal y Territorial (Ejercicio Base 2025/2026)

### 3.1. Extensibilidad Territorial y Gobernanza Explícita
El modelo de datos debe diseñarse de forma jerárquica (`Estado` -> `Comunidad Autónoma` -> `Municipio`) para escalar a todo el territorio español en el futuro. 

Para la **v1**, se cargarán datos reales y específicos de:
1. **Nivel Estatal:** Gobierno de España (Normativa estatal consolidada 2025/2026 y Presupuestos/Ejecución IGAE).
2. **Nivel Autonómico:**
   * **Illes Balears** (Govern de les Illes Balears).
   * **Andalucía** (Junta de Andalucía).
3. **Nivel Municipal (4 municipios piloto):**
   * **Palma** (Ajuntament de Palma - Mallorca).
   * **Inca** (Ajuntament d'Inca - Mallorca).
   * **Granada** (Ayuntamiento de Granada).
   * **Atarfe** (Ayuntamiento de Atarfe - Granada).

> **Requisito Institucional:** Cada regla fiscal, tramo o partida presupuestaria almacenada en base de datos debe incluir el campo `governing_body` (órgano competente y gobierno vigente en el ejercicio fiscal) y `fiscal_year` (`2025/2026`).

### 3.2. Perfiles de Contribuyente Soportados (v1)
1. **Trabajador por cuenta ajena:** Cálculo de cotizaciones a la Seguridad Social (contingencias comunes, desempleo, FP, MEI) + IRPF (tarifa estatal + tarifa autonómica correspondiente + mínimos personales/familiares + reducción por rendimientos del trabajo).
2. **Trabajador Autónomo (RETA):** Cotización según sistema de tramos por rendimientos netos reales (2025/2026) + IRPF (estimación directa simplificada/normal, gastos de difícil justificación y tarifas estatal/autonómica).
3. **Pensionista:** Cálculo de IRPF aplicado a prestaciones públicas de jubilación/incapacidad (aplicando exenciones legales aplicables).
4. **Consumidor sin rentas sujetas (Estudiantes / Desempleados / Rentas exentas):** Tributación indirecta (IVA e Impuestos Especiales) y tasas locales, demostrando su contribución real al sistema.

### 3.3. Motor de Impuestos Indirectos y Locales (UX Híbrida)
* **Sistema Híbrido de Entrada:** El formulario precargará **valores por defecto** inferidos estadísticamente según el perfil y territorio (basados en la Encuesta de Presupuestos Familiares del INE) y ofrecerá **sliders rápidos por categorías** con opción de despliegue para ajuste fino:
  * **IVA (Ley 37/1992):** Tipo General (21%), Tipo Reducido (10%) y Tipo Superreducido (4%).
  * **Impuestos Especiales (Ley 38/1992):** Hidrocarburos (litros/km estimados), Electricidad, Alcohol y Labores del Tabaco.
  * **Impuestos Municipales (Opcional/Estimado según municipio):** IBI (Impuesto sobre Bienes Inmuebles según tipo de gravamen municipal) e IVTM (Impuesto sobre Vehículos de Tracción Mecánica).

---

## 4. Requisitos Pedagógicos, Trazabilidad y UI/UX

### 4.1. Argumentación Empírica de Cambios Normativos
El sistema debe incluir una tabla/entidad `tax_policy_changes` vinculada a los impuestos y ejercicios fiscales. Solo se documentarán variaciones impositivas respaldadas por **razones empíricas y jurídicas verificables** (ej. medidas fiscales por emergencias climáticas/catástrofes naturales, ajustes por inflación en rentas bajas, incentivos de transición energética).

### 4.2. Trazabilidad Disimulada de Fuentes Oficiales (Micro-UX)
* Todo porcentaje, tramo impositivo, reparto presupuestario o coste unitario de servicio público debe tener asociado un metadato `source_reference` (con cita legal/estadística exacta y URL oficial: BOE, AEAT, IGAE, INE, Ordenanzas Municipales).
* **Regla de Diseño Visual:** Las fuentes **no deben saturar ni ensuciar la interfaz**. Se mostrarán de forma disimulada mediante un icono informativo minimalista (`ⓘ`) o enlace discreto en el pie de cada tarjeta que, al hacer clic o *hover*, despliegue un *popover* limpio con la referencia normativa exacta.

---

## 5. Mecánicas de Gamificación (v1)

1. **Desbloqueo de "Impacto Tangible":**
   * Traducir los euros aportados por el usuario en cada nivel administrativo (Estatal, Autonómico, Municipal) a **unidades reales de servicios públicos** utilizando costes unitarios oficiales (Ministerio de Sanidad, EDUCAbase, IGAE, presupuestos locales):
     * *Ejemplo:* "Con tu aportación autonómica has financiado X días de estancia hospitalaria, Y consultas de atención primaria y Z meses de plaza escolar pública".
     * *Ejemplo municipal:* "Con tu aportación local a Palma/Granada has cubierto X metros cuadrados de mantenimiento de parques, alumbrado público y recogida de residuos durante un año".
   * Sistema de **Insignias Cívicas** desbloqueables según el área de mayor impacto (ej. *Pilar Sanitario*, *Impulsor Educativo*, *Sostén Municipal*, *Motor de Infraestructuras*).

2. **Simulador Inverso ("¿Qué pasaría si no existiera lo público?"):**
   * Módulo interactivo que calcula el coste equivalente a precios de mercado privado de los servicios públicos que el usuario (y su unidad familiar) utiliza o tiene garantizados (seguro médico privado sin copagos ni carencias, matrícula escolar/universitaria privada, abono transporte sin subvencionar, infraestructuras), contrastándolo con su aportación fiscal real.

---

## 6. Convenciones de Código y Buenas Prácticas
* **Backend:** Tipado estricto en Python (`typing`), docstrings en funciones del motor fiscal explicando la fórmula legal aplicada, tests unitarios con `pytest` para cada perfil fiscal y municipio.
* **Frontend:** Arquitectura modular por *features* (`simulator`, `gamification`, `inverse-simulator`, `auth`, `shared/components/source-popover`), uso de Angular Signals, diseño limpio basado en variables CSS (paleta institucional moderna, accesible WCAG AA).
* **Datos:** Prohibido inventar porcentajes fiscales o presupuestarios. Todos los datos deben cargarse mediante scripts de *seeding* idempotentes documentados en `FISCAL_DATA_SEED_2025_2026.md`.