# FISCAL_DATA_SEED_2025_2026.md — Base de Datos Normativa y Presupuestaria

Este documento sirve como referencia técnica para poblar (`seed`) la base de datos PostgreSQL de la aplicación con datos reales del ordenamiento jurídico-tributario español, asegurando trazabilidad hacia fuentes primarias oficiales.

---

## 1. Gobernanza y Contexto Institucional (Ejercicio 2025/2026)

Cada registro territorial en la tabla `jurisdictions` debe almacenar su órgano de gobierno:
* **España (Nivel Estatal):** Gobierno de España — Cortes Generales / Ministerio de Hacienda.
* **Illes Balears (Nivel Autonómico):** Govern de les Illes Balears (Conselleria d'Economia, Hisenda i Innovació).
* **Andalucía (Nivel Autonómico):** Junta de Andalucía (Consejería de Economía, Hacienda y Fondos Europeos).
* **Municipios Piloto:**
  * `Palma` (Illes Balears): Ajuntament de Palma.
  * `Inca` (Illes Balears): Ajuntament d'Inca.
  * `Granada` (Andalucía): Ayuntamiento de Granada.
  * `Atarfe` (Andalucía): Ayuntamiento de Atarfe.

---

## 2. Cambios Normativos con Justificación Empírica (`tax_policy_changes`)

Para la sección pedagógica de evolución fiscal, el *seed* debe incluir estos hitos normativos reales con su causa empírica documentada:

1. **Exenciones fiscales por emergencias climáticas y catástrofes (RDL 16/2025):**
   * *Impuesto afectado:* IRPF (Estatal).
   * *Cambio:* Exención en el IRPF de las ayudas públicas concedidas por daños personales y materiales derivados de incendios forestales graves y emergencias de protección civil.
   * *Justificación empírica:* Necesidad de evitar que las indemnizaciones de reconstrucción y subsistencia recibidas por damnificados de catástrofes naturales tributen como ganancia patrimonial, garantizando la integridad de la ayuda pública.
   * *Fuente:* Boletín Oficial del Estado (BOE) — Real Decreto-ley 16/2025.

2. **Alivio fiscal a rentas bajas y perceptores de desempleo (Ley IRPF / RDL 2/2026):**
   * *Impuesto afectado:* IRPF (Estatal).
   * *Cambio:* Elevación de la reducción por obtención de rendimientos del trabajo (hasta 7.302 € para rentas bajas), elevación del límite de obligación de declarar con dos o más pagadores a 15.876 € (alineado con el SMI) y supresión de la obligación universal de presentar declaración de IRPF a perceptores de prestaciones por desempleo.
   * *Justificación empírica:* Compensar el impacto de la inflación y las subidas del Salario Mínimo Interprofesional (SMI) para evitar que los trabajadores con salarios mínimos sufran progresividad en frío, además de reducir cargas administrativas a personas en situación de desempleo.
   * *Fuente:* BOE (Ley 35/2006 del IRPF consolidada y RDL 2/2026) / Agencia Tributaria (AEAT).

3. **Deducciones por eficiencia energética y movilidad eléctrica (Prórroga 2026):**
   * *Impuesto afectado:* IRPF (Estatal).
   * *Cambio:* Prórroga hasta el 31 de diciembre de 2026 de las deducciones (20%, 40% y 60%) por obras de mejora de eficiencia energética en viviendas y deducción del 15% por adquisición de vehículos eléctricos enchufables y puntos de recarga.
   * *Justificación empírica:* Cumplimiento de los objetivos europeos de descarbonización del parque edificado y reducción de emisiones de transporte recogidos en el Plan Nacional Integrado de Energía y Clima (PNIEC).
   * *Fuente:* BOE / Ministerio para la Transición Ecológica y el Reto Demográfico.

4. **Incentivos al alquiler de vivienda habitual en zonas tensionadas:**
   * *Impuesto afectado:* IRPF (Rendimientos del capital inmobiliario).
   * *Cambio:* Reducción general del 50% sobre el rendimiento neto del alquiler de vivienda habitual, ampliable al 60% (rehabilitación), 70% (alquiler a jóvenes de 18 a 35 años) y 90% (rebaja de renta superior al 5% en zonas de mercado residencial tensionado).
   * *Justificación empírica:* Evidencia de tensionamiento en los precios del alquiler urbano y dificultad de emancipación juvenil; uso del incentivo fiscal para aumentar la oferta de alquiler asequible.
   * *Fuente:* Ley 12/2023 por el Derecho a la Vivienda y Ley 35/2006 del IRPF (BOE).

---

## 3. Parámetros del Motor de Cálculo (Estructura para el Seed)

### 3.1. IRPF — Escala Estatal General (Referencia Base)
* Hasta 12.450 €: `9,50%`
* De 12.450 € a 20.200 €: `12,00%`
* De 20.200 € a 35.200 €: `15,00%`
* De 35.200 € a 60.000 €: `18,50%`
* De 60.000 € a 300.000 €: `22,50%`
* Más de 300.000 €: `24,50%`
* *Fuente:* Art. 63 Ley 35/2006 del IRPF (BOE).

### 3.2. IRPF — Escalas Autonómicas Piloto
* **Illes Balears:** Escala autonómica vigente aprobada por la Llei de Pressupostos Generals de la Comunitat Autònoma de les Illes Balears (BOIB). Tramos desde el `9,00%` (primer tramo hasta 10.000 €) hasta el `24,75%` (rentas superiores a 175.000 €).
* **Andalucía:** Escala autonómica deflactada vigente (Decreto Legislativo 1/2018 y Ley de Presupuestos de la Comunidad Autónoma de Andalucía - BOJA). Tramos desde el `9,50%` (hasta 13.000 €) hasta el `22,50%` (más de 120.000 €).

### 3.3. Cotizaciones Sociales (2025/2026)
* **Cuenta Ajena (Trabajador):** Contingencias comunes (`4,70%`) + Desempleo (`1,55%` indefinido / `1,60%` temporal) + Formación Profesional (`0,10%`) + Mecanismo de Equidad Intergeneracional - MEI (`0,13%` en 2025 / `0,15%` en 2026 a cargo del trabajador). *Fuente:* Orden de Cotización anual (BOE) y Seguridad Social.
* **Autónomos (RETA):** Tabla de 15 tramos de rendimientos netos mensuales (desde `< 670 €` hasta `> 6.000 €`) con bases mínimas y cuotas mensuales reguladas en el RDL 13/2022 y Orden de Cotización 2025/2026. *Fuente:* Tesorería General de la Seguridad Social (TGSS - Import@ss).

### 3.4. Impuestos Indirectos (Estatal + Cesión Autonómica)
* **IVA:** General `21%`, Reducido `10%`, Superreducido `4%` (Ley 37/1992 del IVA - BOE). *(Nota: El 50% de la recaudación líquida del IVA se cede a las Comunidades Autónomas según Ley 22/2009 de financiación autonómica).*
* **Impuestos Especiales:** Hidrocarburos (gasolina sin plomo ~0,472 €/litro; gasóleo automoción ~0,379 €/litro), Electricidad (`5,11269632%`), Alcohol y Tabaco (Ley 38/1992 - BOE).

### 3.5. Tributos Municipales Piloto (Ordenanzas Fiscales)
El *seed* debe cargar los tipos vigentes de IBI urbano y coeficientes de IVTM de las ordenanzas municipales de:
* **Palma:** Ordenanzas Fiscales Ajuntament de Palma (BOIB) — IBI urbano general (`0,445%` aprox. según valor catastral).
* **Inca:** Ordenanzas Fiscales Ajuntament d'Inca (BOIB).
* **Granada:** Ordenanzas Fiscales Ayuntamiento de Granada (BOP Granada).
* **Atarfe:** Ordenanzas Fiscales Ayuntamiento de Atarfe (BOP Granada).

---

## 4. Reparto Funcional del Gasto (COFOG) y Costes Unitarios

Para el cálculo del **Impacto Tangible**, usar las distribuciones oficiales de:
1. **IGAE (Clasificación Funcional COFOG - España):** Pensiones y Protección Social (~39%), Sanidad (~15%), Educación (~10%), Servicios Públicos Generales y Deuda (~14%), Asuntos Económicos/Infraestructuras (~10%), Orden Público y Defensa (~6%), Resto (~6%).
2. **Presupuestos Autonómicos (BOIB / BOJA):** En Illes Balears y Andalucía, más del **60-65% del presupuesto autonómico** se destina directamente a **Sanidad (IB-Salut / SAS)** y **Educación**.
3. **Costes Unitarios Oficiales de Referencia (para desbloqueo de hitos):**
   * Coste medio por alumno/año en enseñanza pública no universitaria: `~7.200 €` (Fuente: *EDUCAbase - Ministerio de Educación*).
   * Coste medio de una consulta de Atención Primaria: `~55 €` | Urgencia hospitalaria: `~210 €` | Día de estancia hospitalaria: `~850 €` (Fuente: *Portal Estadístico del SNS - Ministerio de Sanidad*).
   * Coste medio anual por habitante de servicios municipales básicos (limpieza viaria, recogida de residuos, alumbrado, parques y policía local): `~450 € - 650 €/hab.` según municipio (Fuente: *Presupuestos Municipales / Ministerio de Hacienda*).