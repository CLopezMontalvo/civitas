import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'civitas-landing-page',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <!-- SECCIÓN 1: EN QUÉ CONSISTE CIVITAS (fondo blanco, layout abierto) -->
    <section class="band band--hero" aria-labelledby="hero-title">
      <div class="band__inner hero-grid">
        <div class="hero-copy">
          <span class="eyebrow">Transparencia Fiscal y Retorno Social · España 2025/2026</span>
          <h1 id="hero-title">
            Tus impuestos no desaparecen:
            <span class="highlight-emerald">construyen el lugar donde vives</span>
          </h1>
          <p class="hero-lead">
            <strong>Civitas</strong> traduce tu esfuerzo fiscal real (IRPF, IVA, cotizaciones e impuestos locales)
            en servicios públicos tangibles en tu municipio y comunidad autónoma.
          </p>

          <div class="hero-pills" aria-label="Características clave">
            <span class="pill">Estado · CCAA · Ayuntamiento</span>
            <span class="pill">100% Anónimo (RGPD)</span>
            <span class="pill">Fuentes BOE e IGAE</span>
          </div>

          <div class="hero-actions">
            <a routerLink="/simulador" class="btn btn--emerald cta-primary">
              <span>Calcular mi aportación ahora</span>
              <span aria-hidden="true">→</span>
            </a>
            <a routerLink="/simulador-inverso" class="btn btn--ghost cta-secondary">
              ¿Y si no existiera lo público?
            </a>
          </div>
        </div>

        <figure class="hero-visual" tabindex="0">
          <svg
            class="svg-scene"
            viewBox="0 0 560 360"
            role="img"
            aria-label="Ilustración interactiva: una ciudadana con maletín entrega una moneda cívica que traza conexiones iluminadas hacia un hospital, una escuela y un autobús urbano"
          >
            <line x1="24" y1="330" x2="536" y2="330" class="stroke-muted" />

            <!-- Conexiones guía y energizadas -->
            <path d="M226 170 C292 170 298 76 352 76" class="flow-guide" />
            <path d="M226 172 C282 172 312 186 352 186" class="flow-guide" />
            <path d="M226 174 C292 174 298 292 352 292" class="flow-guide" />
            <path d="M226 170 C292 170 298 76 352 76" class="flow-trace flow-trace--1" />
            <path d="M226 172 C282 172 312 186 352 186" class="flow-trace flow-trace--2" />
            <path d="M226 174 C292 174 298 292 352 292" class="flow-trace flow-trace--3" />

            <!-- Ciudadana con maletín: cabeza, cuello, torso con chaqueta, piernas y brazos -->
            <g class="hero-citizen">
              <path d="M69 118 Q69 96 90 96 Q111 96 111 118 Q100 106 90 106 Q80 106 69 118 Z" class="hair" />
              <circle cx="90" cy="120" r="22" class="stroke-primary fill-surface" />
              <path d="M90 142 V152" class="stroke-primary" />
              <path d="M62 164 Q62 152 76 152 H104 Q118 152 118 164 V236 H62 Z" class="stroke-primary fill-surface" />
              <!-- Solapas y corbata -->
              <path d="M80 152 L90 172 L100 152" class="stroke-emerald" />
              <path d="M90 172 V200" class="stroke-emerald" />
              <!-- Piernas y zapatos -->
              <path d="M76 236 V324 M104 236 V324" class="stroke-primary" />
              <path d="M68 324 H84 M96 324 H112" class="stroke-primary" />
              <!-- Brazo izquierdo con maletín -->
              <path d="M62 166 Q50 202 56 242" class="stroke-primary" />
              <rect x="38" y="242" width="38" height="28" rx="5" class="stroke-amber fill-surface" />
              <path d="M49 242 V235 H65 V242" class="stroke-amber" />
              <path d="M38 254 H76" class="stroke-amber" />
              <!-- Brazo derecho extendido ofreciendo la moneda -->
              <path d="M118 168 Q152 182 178 172" class="stroke-primary" />
            </g>

            <!-- Moneda cívica -->
            <g class="hero-coin">
              <circle cx="204" cy="170" r="30" class="coin-halo" />
              <circle cx="204" cy="170" r="22" class="coin-body" />
              <path d="M212 160 A11 11 0 1 0 212 180" class="coin-symbol" />
              <line x1="194" y1="167" x2="208" y2="167" class="coin-symbol" />
              <line x1="194" y1="173" x2="206" y2="173" class="coin-symbol" />
            </g>

            <!-- Servicio 1: Hospital -->
            <g class="hero-service hero-service--hospital">
              <rect x="352" y="30" width="188" height="92" rx="10" class="service-card" />
              <rect x="366" y="44" width="52" height="78" rx="4" class="stroke-primary fill-surface" />
              <path d="M392 54 V70 M384 62 H400" class="stroke-emerald-thick" />
              <path d="M376 86 H386 M398 86 H408" class="stroke-primary" />
              <path d="M384 122 V102 H400 V122" class="stroke-primary" />
              <text x="430" y="72" class="svg-label-title">Sanidad</text>
              <text x="430" y="90" class="svg-label-sub">Hospitales · CAP</text>
            </g>

            <!-- Servicio 2: Escuela -->
            <g class="hero-service hero-service--school">
              <rect x="352" y="140" width="188" height="92" rx="10" class="service-card" />
              <path d="M362 178 L390 156 L418 178 Z" class="stroke-primary fill-surface" />
              <path d="M390 156 V146 L402 150 L390 154" class="stroke-amber" />
              <rect x="368" y="178" width="44" height="42" class="stroke-primary fill-surface" />
              <circle cx="390" cy="168" r="3.5" class="stroke-emerald" />
              <path d="M384 220 V198 H396 V220" class="stroke-primary" />
              <text x="430" y="184" class="svg-label-title">Educación</text>
              <text x="430" y="202" class="svg-label-sub">Escuelas · Becas</text>
            </g>

            <!-- Servicio 3: Autobús -->
            <g class="hero-service hero-service--bus">
              <rect x="352" y="250" width="188" height="84" rx="10" class="service-card" />
              <rect x="364" y="268" width="62" height="34" rx="7" class="stroke-primary fill-surface" />
              <path d="M364 284 H426 M385 268 V284 M406 268 V284" class="stroke-primary" />
              <circle cx="378" cy="306" r="5" class="stroke-emerald fill-surface" />
              <circle cx="412" cy="306" r="5" class="stroke-emerald fill-surface" />
              <text x="438" y="287" class="svg-label-title">Movilidad</text>
              <text x="438" y="305" class="svg-label-sub">Bus · Parques · Luz</text>
            </g>
          </svg>
          <figcaption class="visual-hint">Pasa el ratón por la escena para activar el retorno fiscal</figcaption>
        </figure>
      </div>
    </section>

    <!-- SECCIÓN 2: VALORES (fondo salvia, ancho completo) -->
    <section class="band band--values" aria-labelledby="values-title">
      <div class="band__inner">
        <header class="section-header">
          <h2 id="values-title">Sobre qué valores se sostiene Civitas</h2>
          <p>Tres principios para entender cómo lo común protege nuestro proyecto de vida.</p>
        </header>

        <div class="values-grid">
          <!-- Valor 1: Universalidad -->
          <article class="value" tabindex="0">
            <svg
              class="svg-scene value__art"
              viewBox="0 0 300 190"
              role="img"
              aria-label="Ilustración de tres personas: un estudiante con mochila y café, una médica con bata y cruz sanitaria y una persona mayor con bastón, unidos bajo un mismo arco"
            >
              <rect x="4" y="4" width="292" height="182" rx="16" class="svg-canvas-bg" />
              <line x1="24" y1="162" x2="276" y2="162" class="stroke-muted" />

              <path d="M70 44 Q150 8 230 44" class="flow-guide" />
              <path d="M70 44 Q150 8 230 44" class="value-arc-trace" />
              <circle cx="150" cy="26" r="6" class="value-spark" />

              <!-- Estudiante con mochila y café -->
              <g class="person-student">
                <rect x="42" y="94" width="16" height="36" rx="6" class="stroke-amber fill-surface" />
                <path d="M57 74 Q57 56 70 56 Q83 56 83 74 Q76 66 70 66 Q64 66 57 74 Z" class="hair" />
                <circle cx="70" cy="76" r="14" class="stroke-primary fill-surface" />
                <path d="M70 90 V95" class="stroke-primary" />
                <path d="M52 108 Q52 96 62 96 H78 Q88 96 88 108 V134 H52 Z" class="stroke-primary fill-surface" />
                <path d="M62 134 V162 M78 134 V162" class="stroke-primary" />
                <path d="M52 104 Q42 120 46 134" class="stroke-primary arm-student" />
                <path d="M88 104 Q98 116 95 124" class="stroke-primary" />
                <rect x="91" y="120" width="13" height="15" rx="2" class="stroke-amber fill-surface" />
                <path d="M104 124 C109 124 109 131 104 131" class="stroke-amber" />
                <path d="M94 116 Q96 111 94 106 M100 116 Q102 111 100 106" class="coffee-steam" />
              </g>

              <!-- Médica con bata y cruz -->
              <g class="person-doctor">
                <path d="M134 70 Q134 50 150 50 Q166 50 166 70 Q158 60 150 60 Q142 60 134 70 Z" class="hair" />
                <circle cx="150" cy="72" r="15" class="stroke-primary fill-surface" />
                <path d="M150 87 V93" class="stroke-primary" />
                <path d="M130 108 Q130 94 142 94 H158 Q170 94 170 108 V144 H130 Z" class="stroke-primary fill-surface" />
                <path d="M150 98 V144" class="stroke-muted" />
                <path d="M159 110 V118 M155 114 H163" class="stroke-emerald" />
                <path d="M142 96 Q142 112 150 112" class="stroke-emerald" />
                <circle cx="150" cy="114" r="2.5" class="stroke-emerald fill-surface" />
                <path d="M141 144 V162 M159 144 V162" class="stroke-primary" />
                <path d="M130 104 Q120 120 124 134" class="stroke-primary" />
                <path d="M170 104 Q180 120 176 134" class="stroke-primary arm-doctor" />
              </g>

              <!-- Persona mayor con bastón -->
              <g class="person-elder">
                <path d="M216 74 Q216 58 230 58 Q244 58 244 74" class="stroke-muted" />
                <circle cx="230" cy="76" r="14" class="stroke-primary fill-surface" />
                <path d="M224 76 H227 M233 76 H236" class="stroke-primary" />
                <path d="M230 90 V95" class="stroke-primary" />
                <path d="M212 108 Q212 96 222 96 H238 Q248 96 248 108 V136 H212 Z" class="stroke-primary fill-surface" />
                <path d="M230 98 V136" class="stroke-emerald" />
                <path d="M222 136 V162 M238 136 V162" class="stroke-primary" />
                <path d="M212 104 Q202 120 206 134" class="stroke-primary arm-elder" />
                <path d="M248 106 Q258 116 256 126" class="stroke-primary" />
                <path d="M256 162 V124 Q256 116 264 116" class="stroke-amber" />
              </g>
            </svg>
            <div class="value__body">
              <span class="value-tag">Valor 01 · Universalidad</span>
              <h3>Todos aportamos, todos contamos</h3>
              <p>
                Desde un estudiante que compra un café hasta quien trabaja o percibe una pensión:
                cada gesto sostiene nuestra red común.
              </p>
            </div>
          </article>

          <!-- Valor 2: Transparencia y Rigor -->
          <article class="value" tabindex="0">
            <svg
              class="svg-scene value__art"
              viewBox="0 0 300 190"
              role="img"
              aria-label="Ilustración de un documento oficial verificado con una lupa que revela un símbolo de comprobación"
            >
              <rect x="4" y="4" width="292" height="182" rx="16" class="svg-canvas-bg" />

              <rect x="66" y="22" width="122" height="146" rx="8" class="stroke-primary fill-surface" />
              <rect x="82" y="38" width="52" height="8" rx="4" class="doc-header-bar" />
              <circle cx="164" cy="42" r="8" class="stroke-amber fill-surface" />

              <line x1="82" y1="66" x2="172" y2="66" class="doc-line" />
              <line x1="82" y1="82" x2="156" y2="82" class="doc-line doc-line--highlight" />
              <line x1="82" y1="98" x2="170" y2="98" class="doc-line doc-line--highlight" />
              <line x1="82" y1="114" x2="136" y2="114" class="doc-line" />

              <rect x="82" y="134" width="16" height="12" rx="2" class="doc-bar" />
              <rect x="104" y="128" width="16" height="18" rx="2" class="doc-bar doc-bar--emerald" />
              <rect x="126" y="132" width="16" height="14" rx="2" class="doc-bar" />

              <g class="value-lens">
                <line x1="206" y1="124" x2="234" y2="152" class="stroke-primary-thick" />
                <circle cx="184" cy="102" r="32" class="lens-glass" />
                <path d="M169 103 L180 114 L201 90" class="lens-check-base" />
                <path d="M169 103 L180 114 L201 90" class="lens-check-trace" />
              </g>
            </svg>
            <div class="value__body">
              <span class="value-tag">Valor 02 · Transparencia y Rigor</span>
              <h3>Datos oficiales, cero sesgos</h3>
              <p>
                Cada cifra está auditada contra el BOE, AEAT, IGAE, INE y ordenanzas municipales
                verificables artículo por artículo.
              </p>
            </div>
          </article>

          <!-- Valor 3: Corresponsabilidad -->
          <article class="value" tabindex="0">
            <svg
              class="svg-scene value__art"
              viewBox="0 0 300 190"
              role="img"
              aria-label="Ilustración de dos ciudadanos dándose la mano bajo un arco protector, de cuyas manos brota un brote verde que representa la inversión colectiva"
            >
              <rect x="4" y="4" width="292" height="182" rx="16" class="svg-canvas-bg" />
              <line x1="24" y1="162" x2="276" y2="162" class="stroke-muted" />

              <path d="M84 40 Q150 -6 216 40" class="flow-guide" />
              <path d="M84 40 Q150 -6 216 40" class="umbrella-arch-trace" />

              <!-- Brote que nace de las manos unidas -->
              <g class="civic-sprout">
                <path d="M150 108 V84" class="stroke-primary" />
                <path d="M150 96 Q138 94 136 84 Q148 84 150 96" class="sprout-leaf" />
                <path d="M150 90 Q162 88 164 78 Q152 78 150 90" class="sprout-leaf" />
              </g>

              <!-- Ciudadana con maletín (izquierda) -->
              <g class="person-left">
                <path d="M70 66 Q70 48 84 48 Q98 48 98 66 Q91 58 84 58 Q77 58 70 66 Z" class="hair" />
                <circle cx="84" cy="68" r="14" class="stroke-primary fill-surface" />
                <path d="M84 82 V88" class="stroke-primary" />
                <path d="M66 102 Q66 90 76 90 H92 Q102 90 102 102 V132 H66 Z" class="stroke-primary fill-surface" />
                <path d="M76 132 V162 M92 132 V162" class="stroke-primary" />
                <path d="M66 98 Q58 116 62 130" class="stroke-primary" />
                <rect x="48" y="128" width="20" height="16" rx="3" class="stroke-amber fill-surface" />
                <path d="M53 128 V123 H63 V128" class="stroke-amber" />
                <path d="M102 98 Q126 108 146 112" class="stroke-primary" />
              </g>

              <!-- Ciudadano con moneda (derecha) -->
              <g class="person-right">
                <path d="M202 64 Q202 50 216 50 Q230 50 230 64 Q223 58 216 58 Q209 58 202 64 Z" class="hair" />
                <circle cx="216" cy="68" r="14" class="stroke-primary fill-surface" />
                <path d="M216 82 V88" class="stroke-primary" />
                <path d="M198 102 Q198 90 208 90 H224 Q234 90 234 102 V132 H198 Z" class="stroke-primary fill-surface" />
                <path d="M208 132 V162 M224 132 V162" class="stroke-primary" />
                <path d="M234 98 Q242 114 240 126" class="stroke-primary" />
                <circle cx="246" cy="134" r="9" class="coin-body" />
                <path d="M243 134 H249 M246 130 V138" class="coin-symbol" />
                <path d="M198 98 Q174 108 154 112" class="stroke-primary" />
              </g>

              <!-- Manos unidas -->
              <circle cx="150" cy="112" r="6" class="clasp-hands" />
            </svg>
            <div class="value__body">
              <span class="value-tag">Valor 03 · Corresponsabilidad</span>
              <h3>No es "gratis": es nuestra inversión</h3>
              <p>
                Entender lo público como un patrimonio compartido que nos pertenece, nos protege y
                requiere cuidado colectivo.
              </p>
            </div>
          </article>
        </div>
      </div>
    </section>

    <!-- SECCIÓN 3: FINALIDAD ÚLTIMA (degradado institucional, layout abierto) -->
    <section class="band band--purpose" aria-labelledby="purpose-title">
      <div class="band__inner purpose-grid">
        <figure class="purpose-visual" tabindex="0">
          <svg
            class="svg-scene"
            viewBox="0 0 640 250"
            role="img"
            aria-label="Ilustración interactiva: ciudadanos en una orilla, una balanza que se equilibra y un puente cívico que los conecta con el hospital y la escuela de su ciudad"
          >
            <line x1="20" y1="210" x2="620" y2="210" class="stroke-muted" />
            <path d="M230 226 Q266 220 302 226 T374 226 T446 226" class="stroke-muted" />

            <!-- Puente -->
            <line x1="150" y1="204" x2="490" y2="204" class="stroke-primary" />
            <path d="M156 204 Q320 118 484 204" class="flow-guide" />
            <path d="M156 204 Q320 118 484 204" class="bridge-trace" />
            <path d="M222 176 V204 M271 165 V204 M369 165 V204 M418 176 V204" class="bridge-cable" />

            <!-- Orilla izquierda: ciudadana con maletín y estudiante con mochila -->
            <g class="purpose-citizens">
              <path d="M44 124 Q44 108 58 108 Q72 108 72 124 Q65 116 58 116 Q51 116 44 124 Z" class="hair" />
              <circle cx="58" cy="126" r="14" class="stroke-primary fill-surface" />
              <path d="M58 140 V146" class="stroke-primary" />
              <path d="M42 160 Q42 148 52 148 H64 Q74 148 74 160 V182 H42 Z" class="stroke-primary fill-surface" />
              <path d="M51 182 V210 M65 182 V210" class="stroke-primary" />
              <path d="M42 156 Q34 170 38 182" class="stroke-primary" />
              <rect x="26" y="180" width="22" height="16" rx="3" class="stroke-amber fill-surface" />
              <path d="M32 180 V175 H42 V180" class="stroke-amber" />
              <path d="M74 156 Q82 168 80 182" class="stroke-primary" />

              <rect x="88" y="152" width="12" height="28" rx="4" class="stroke-amber fill-surface" />
              <path d="M97 128 Q97 112 109 112 Q121 112 121 128 Q115 120 109 120 Q103 120 97 128 Z" class="hair" />
              <circle cx="109" cy="130" r="12" class="stroke-primary fill-surface" />
              <path d="M109 142 V148" class="stroke-primary" />
              <path d="M95 160 Q95 150 104 150 H114 Q123 150 123 160 V184 H95 Z" class="stroke-primary fill-surface" />
              <path d="M103 184 V210 M115 184 V210" class="stroke-primary" />
              <path d="M123 156 Q136 150 138 138" class="stroke-primary" />
            </g>

            <!-- Orilla derecha: hospital y escuela -->
            <g class="purpose-city">
              <rect x="506" y="124" width="48" height="86" rx="4" class="stroke-primary fill-surface" />
              <path d="M530 134 V150 M522 142 H538" class="stroke-emerald-thick" />
              <rect x="514" y="162" width="9" height="10" rx="1" class="city-window" />
              <rect x="537" y="162" width="9" height="10" rx="1" class="city-window" />
              <path d="M524 210 V190 H536 V210" class="stroke-primary" />

              <path d="M560 162 L590 140 L620 162 Z" class="stroke-primary fill-surface" />
              <path d="M590 140 V128 L601 132 L590 136" class="stroke-amber" />
              <rect x="566" y="162" width="48" height="48" rx="2" class="stroke-primary fill-surface" />
              <rect x="574" y="174" width="9" height="10" rx="1" class="city-window" />
              <rect x="597" y="174" width="9" height="10" rx="1" class="city-window" />
              <path d="M586 210 V194 H594 V210" class="stroke-primary" />
            </g>

            <!-- Balanza central -->
            <line x1="296" y1="204" x2="344" y2="204" class="stroke-primary-thick" />
            <line x1="320" y1="204" x2="320" y2="60" class="stroke-primary-thick" />
            <circle cx="320" cy="60" r="6" class="stroke-emerald-thick fill-surface" />
            <g class="purpose-scale-beam">
              <line x1="228" y1="60" x2="412" y2="60" class="stroke-primary-thick" />
              <path d="M228 60 L212 94 M228 60 L244 94" class="stroke-muted" />
              <path d="M208 94 Q228 108 248 94 Z" class="scale-pan-amber" />
              <circle cx="228" cy="86" r="7" class="coin-body" />
              <path d="M412 60 L396 94 M412 60 L428 94" class="stroke-muted" />
              <path d="M392 94 Q412 108 432 94 Z" class="scale-pan-emerald" />
              <path d="M412 79 V91 M406 85 H418" class="stroke-emerald-thick" />
            </g>
          </svg>
        </figure>

        <div class="purpose-copy">
          <span class="eyebrow">Nuestra Finalidad Última</span>
          <h2 id="purpose-title">De la desconfianza al orgullo cívico con datos reales</h2>
          <p>
            Empoderarte con transparencia total: descubre cuántos días de hospital, plazas escolares
            o servicios urbanos financia tu aportación anual, y compáralo con el coste del mercado privado.
          </p>
          <div class="purpose-actions">
            <a routerLink="/simulador" class="btn btn--primary cta-final">
              <span>Empezar mi simulación fiscal</span>
              <span aria-hidden="true">→</span>
            </a>
            <span class="time-hint">Gratis · Sin registro obligatorio · Menos de 1 minuto</span>
          </div>
        </div>
      </div>
    </section>
  `,
  styles: [`
    /* Compensa el padding inferior de <main> para que el último bloque llegue al pie */
    :host {
      display: block;
      margin-bottom: -2.5rem;
    }

    /* ===== Bandas de ancho completo con fondos diferenciados ===== */
    .band { width: 100%; }
    .band__inner {
      max-width: 1100px;
      margin: 0 auto;
      padding: 4.5rem 1.5rem;
    }
    .band--hero { background: #ffffff; }
    .band--values {
      background: #f0f5f3;
      border-top: 1px solid #dbe6e2;
      border-bottom: 1px solid #dbe6e2;
    }
    .band--purpose {
      background: linear-gradient(135deg, #e8f0ee 0%, #dde9f3 100%);
    }

    .eyebrow {
      display: inline-block;
      font-size: 0.76rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--color-civic-emerald);
      background: var(--color-civic-emerald-soft);
      padding: 0.25rem 0.7rem;
      border-radius: 999px;
      margin-bottom: 0.95rem;
    }

    /* ===== Sección 1 ===== */
    .hero-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      align-items: center;
      gap: 3rem;
    }
    .hero-copy h1 {
      margin: 0 0 1rem;
      font-size: clamp(1.8rem, 3.2vw, 2.55rem);
      line-height: 1.15;
      color: var(--color-primary);
      letter-spacing: -0.02em;
    }
    .highlight-emerald { color: var(--color-civic-emerald); }
    .hero-lead {
      margin: 0 0 1.25rem;
      font-size: 1.06rem;
      color: var(--color-text-secondary);
      line-height: 1.65;
      max-width: 52ch;
    }
    .hero-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      margin-bottom: 1.6rem;
    }
    .pill {
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--color-text-secondary);
      background: #f1f5f9;
      border: 1px solid #cbd5e1;
      padding: 0.28rem 0.7rem;
      border-radius: 999px;
    }
    .hero-actions { display: flex; flex-wrap: wrap; gap: 0.75rem; }
    .cta-primary, .cta-final {
      padding: 0.8rem 1.4rem;
      font-size: 1rem;
      box-shadow: 0 4px 12px rgba(15, 118, 110, 0.22);
    }
    .hero-visual, .purpose-visual { margin: 0; cursor: pointer; outline: none; }
    .hero-visual:focus-visible, .purpose-visual:focus-visible {
      outline: 3px solid #2563eb;
      outline-offset: 6px;
      border-radius: 12px;
    }
    .visual-hint {
      margin-top: 0.5rem;
      text-align: center;
      font-size: 0.76rem;
      color: var(--color-text-muted);
      font-weight: 500;
    }

    /* ===== Sección 2 ===== */
    .section-header { text-align: center; margin-bottom: 2.5rem; }
    .section-header h2 { margin: 0 0 0.4rem; font-size: 1.7rem; color: var(--color-primary); }
    .section-header p { margin: 0; color: var(--color-text-secondary); font-size: 1rem; }
    .values-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 2.5rem;
    }
    .value { display: flex; flex-direction: column; gap: 1.1rem; cursor: pointer; outline: none; }
    .value:focus-visible { outline: 3px solid #2563eb; outline-offset: 6px; border-radius: 12px; }
    .value__art { transition: transform 0.3s ease; }
    .value:hover .value__art, .value:focus .value__art { transform: translateY(-4px); }
    .value__body { display: flex; flex-direction: column; gap: 0.4rem; }
    .value__body h3 { margin: 0; font-size: 1.12rem; color: var(--color-primary); }
    .value__body p { margin: 0; font-size: 0.9rem; color: var(--color-text-secondary); line-height: 1.55; }
    .value-tag {
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--color-civic-emerald);
    }

    /* ===== Sección 3 ===== */
    .purpose-grid {
      display: grid;
      grid-template-columns: 1.1fr 0.9fr;
      align-items: center;
      gap: 3rem;
    }
    .purpose-copy h2 {
      margin: 0 0 0.8rem;
      font-size: 1.65rem;
      color: var(--color-primary);
      line-height: 1.22;
    }
    .purpose-copy p {
      margin: 0 0 1.35rem;
      color: var(--color-text-secondary);
      font-size: 1rem;
      line-height: 1.65;
    }
    .purpose-actions { display: flex; flex-direction: column; align-items: flex-start; gap: 0.55rem; }
    .time-hint { font-size: 0.8rem; color: var(--color-text-secondary); font-weight: 500; }

    /* ===== SVG base (Line Art monoline) ===== */
    .svg-scene { width: 100%; height: auto; display: block; overflow: visible; }
    .svg-canvas-bg { fill: #ffffff; stroke: #d5e1dd; stroke-width: 1.25; }
    .fill-surface { fill: #ffffff; }
    .hair { fill: var(--color-primary); stroke: none; }

    .stroke-primary, .stroke-primary-thick, .stroke-emerald, .stroke-emerald-thick,
    .stroke-amber, .stroke-muted {
      fill: none;
      stroke-linecap: round;
      stroke-linejoin: round;
    }
    .stroke-primary { stroke: var(--color-primary); stroke-width: 2.2; }
    .stroke-primary-thick { stroke: var(--color-primary); stroke-width: 3; }
    .stroke-emerald { stroke: var(--color-civic-emerald); stroke-width: 2.2; }
    .stroke-emerald-thick { stroke: var(--color-civic-emerald); stroke-width: 3; }
    .stroke-amber { stroke: var(--color-amber); stroke-width: 2.2; }
    .stroke-muted { stroke: #94a3b8; stroke-width: 1.75; }
    .fill-surface.stroke-primary, .fill-surface.stroke-emerald,
    .fill-surface.stroke-amber, .fill-surface.stroke-emerald-thick { fill: #ffffff; }

    .svg-label-title { font-family: var(--font-sans); font-size: 13px; font-weight: 700; fill: var(--color-primary); }
    .svg-label-sub { font-family: var(--font-sans); font-size: 10px; font-weight: 500; fill: var(--color-text-muted); }

    .service-card {
      fill: #ffffff;
      stroke: var(--color-border);
      stroke-width: 1.5;
      transition: stroke 0.3s ease, fill 0.3s ease;
    }

    .coin-halo {
      fill: #fef3c7;
      opacity: 0.65;
      transition: transform 0.35s ease, opacity 0.35s ease;
      transform-box: view-box;
      transform-origin: 204px 170px;
    }
    .coin-body { fill: #fef3c7; stroke: var(--color-amber); stroke-width: 2.2; }
    .coin-symbol { fill: none; stroke: var(--color-amber); stroke-width: 2.2; stroke-linecap: round; }
    .hero-coin {
      transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
      transform-box: view-box;
      transform-origin: 204px 170px;
    }

    .flow-guide {
      fill: none;
      stroke: #cbd5e1;
      stroke-width: 2;
      stroke-dasharray: 5 5;
      stroke-linecap: round;
    }
    .flow-trace {
      fill: none;
      stroke: var(--color-civic-emerald);
      stroke-width: 2.6;
      stroke-linecap: round;
      stroke-dasharray: 260;
      stroke-dashoffset: 260;
      transition: stroke-dashoffset 0.7s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .flow-trace--2 { transition-delay: 0.08s; }
    .flow-trace--3 { transition-delay: 0.16s; }
    .hero-service { transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1); }

    .hero-visual:hover .hero-coin, .hero-visual:focus .hero-coin { transform: translateY(-4px) scale(1.08); }
    .hero-visual:hover .coin-halo, .hero-visual:focus .coin-halo { transform: scale(1.25); opacity: 0.95; }
    .hero-visual:hover .flow-trace, .hero-visual:focus .flow-trace { stroke-dashoffset: 0; }
    .hero-visual:hover .hero-service, .hero-visual:focus .hero-service { transform: translateY(-4px); }
    .hero-visual:hover .hero-service--school, .hero-visual:focus .hero-service--school { transition-delay: 0.08s; }
    .hero-visual:hover .hero-service--bus, .hero-visual:focus .hero-service--bus { transition-delay: 0.16s; }
    .hero-visual:hover .service-card, .hero-visual:focus .service-card { stroke: var(--color-civic-emerald); fill: #f0fdfa; }

    /* ===== Valor 1: Universalidad ===== */
    .value-arc-trace {
      fill: none;
      stroke: var(--color-civic-emerald);
      stroke-width: 2.5;
      stroke-linecap: round;
      stroke-dasharray: 200;
      stroke-dashoffset: 200;
      transition: stroke-dashoffset 0.65s ease;
    }
    .value-spark {
      fill: #ffffff;
      stroke: var(--color-amber);
      stroke-width: 2;
      transition: transform 0.35s ease, fill 0.35s ease;
      transform-box: view-box;
      transform-origin: 150px 26px;
    }
    .arm-student, .arm-doctor, .arm-elder {
      transition: transform 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
      transform-box: view-box;
    }
    .arm-student { transform-origin: 52px 104px; }
    .arm-doctor { transform-origin: 170px 104px; }
    .arm-elder { transform-origin: 212px 104px; }
    .coffee-steam {
      fill: none;
      stroke: var(--color-amber);
      stroke-width: 1.8;
      stroke-linecap: round;
      opacity: 0.5;
      transition: transform 0.45s ease, opacity 0.45s ease;
    }
    .value:hover .value-arc-trace, .value:focus .value-arc-trace { stroke-dashoffset: 0; }
    .value:hover .value-spark, .value:focus .value-spark { transform: scale(1.3); fill: #fef3c7; }
    .value:hover .arm-student, .value:focus .arm-student { transform: rotate(125deg); }
    .value:hover .arm-doctor, .value:focus .arm-doctor { transform: rotate(-125deg); }
    .value:hover .arm-elder, .value:focus .arm-elder { transform: rotate(125deg); }
    .value:hover .coffee-steam, .value:focus .coffee-steam { transform: translateY(-5px); opacity: 1; }

    /* ===== Valor 2: Transparencia ===== */
    .doc-header-bar { fill: var(--color-primary); }
    .doc-line { stroke: #cbd5e1; stroke-width: 2.5; stroke-linecap: round; transition: stroke 0.3s ease; }
    .doc-bar { fill: #cbd5e1; transition: fill 0.35s ease; }
    .doc-bar--emerald { fill: var(--color-civic-emerald-soft); stroke: var(--color-civic-emerald); stroke-width: 1.5; }
    .value-lens {
      transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1);
      transform-box: view-box;
      transform-origin: 184px 102px;
    }
    .lens-glass {
      fill: #ffffff;
      fill-opacity: 0.92;
      stroke: var(--color-primary);
      stroke-width: 2.8;
      transition: stroke 0.3s ease;
    }
    .lens-check-base { fill: none; stroke: #cbd5e1; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; }
    .lens-check-trace {
      fill: none;
      stroke: var(--color-civic-emerald);
      stroke-width: 3.2;
      stroke-linecap: round;
      stroke-linejoin: round;
      stroke-dasharray: 50;
      stroke-dashoffset: 50;
      transition: stroke-dashoffset 0.45s ease 0.12s;
    }
    .value:hover .value-lens, .value:focus .value-lens { transform: translate(-8px, -6px) scale(1.07); }
    .value:hover .lens-glass, .value:focus .lens-glass { stroke: var(--color-civic-emerald); }
    .value:hover .lens-check-trace, .value:focus .lens-check-trace { stroke-dashoffset: 0; }
    .value:hover .doc-line--highlight, .value:focus .doc-line--highlight { stroke: var(--color-civic-emerald); }
    .value:hover .doc-bar--emerald, .value:focus .doc-bar--emerald { fill: var(--color-civic-emerald); }

    /* ===== Valor 3: Corresponsabilidad ===== */
    .umbrella-arch-trace {
      fill: none;
      stroke: var(--color-civic-emerald);
      stroke-width: 3;
      stroke-linecap: round;
      stroke-dasharray: 220;
      stroke-dashoffset: 220;
      transition: stroke-dashoffset 0.65s ease;
    }
    .sprout-leaf { fill: #ccfbf1; stroke: var(--color-civic-emerald); stroke-width: 2; stroke-linejoin: round; transition: fill 0.35s ease; }
    .civic-sprout {
      transition: transform 0.45s cubic-bezier(0.34, 1.56, 0.64, 1);
      transform-box: view-box;
      transform-origin: 150px 108px;
    }
    .clasp-hands {
      fill: #ffffff;
      stroke: var(--color-civic-emerald);
      stroke-width: 2.4;
      transition: transform 0.35s ease, fill 0.35s ease;
      transform-box: view-box;
      transform-origin: 150px 112px;
    }
    .value:hover .umbrella-arch-trace, .value:focus .umbrella-arch-trace { stroke-dashoffset: 0; }
    .value:hover .civic-sprout, .value:focus .civic-sprout { transform: scale(1.35); }
    .value:hover .sprout-leaf, .value:focus .sprout-leaf { fill: #99f6e4; }
    .value:hover .clasp-hands, .value:focus .clasp-hands { transform: scale(1.25); fill: #ccfbf1; }

    /* ===== Sección 3: balanza y puente ===== */
    .bridge-trace {
      fill: none;
      stroke: var(--color-civic-emerald);
      stroke-width: 3;
      stroke-linecap: round;
      stroke-dasharray: 420;
      stroke-dashoffset: 420;
      transition: stroke-dashoffset 0.8s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .bridge-cable { fill: none; stroke: #94a3b8; stroke-width: 1.75; stroke-linecap: round; transition: stroke 0.4s ease; }
    .purpose-scale-beam {
      transform: rotate(-6deg);
      transform-box: view-box;
      transform-origin: 320px 60px;
      transition: transform 0.65s cubic-bezier(0.34, 1.56, 0.64, 1);
    }
    .scale-pan-amber { fill: #fef3c7; stroke: var(--color-amber); stroke-width: 2; stroke-linejoin: round; }
    .scale-pan-emerald { fill: #ccfbf1; stroke: var(--color-civic-emerald); stroke-width: 2; stroke-linejoin: round; }
    .city-window { fill: #e2e8f0; stroke: var(--color-primary); stroke-width: 1.2; transition: fill 0.35s ease; }
    .purpose-citizens { transition: transform 0.5s ease; }
    .purpose-visual:hover .purpose-scale-beam, .purpose-visual:focus .purpose-scale-beam { transform: rotate(0deg); }
    .purpose-visual:hover .bridge-trace, .purpose-visual:focus .bridge-trace { stroke-dashoffset: 0; }
    .purpose-visual:hover .bridge-cable, .purpose-visual:focus .bridge-cable { stroke: var(--color-civic-emerald); }
    .purpose-visual:hover .city-window, .purpose-visual:focus .city-window { fill: #fde68a; }
    .purpose-visual:hover .purpose-citizens, .purpose-visual:focus .purpose-citizens { transform: translateX(8px); }

    /* ===== Responsive ===== */
    @media (max-width: 960px) {
      .band__inner { padding: 3rem 1.25rem; }
      .hero-grid, .purpose-grid { grid-template-columns: 1fr; gap: 2rem; }
      .values-grid { grid-template-columns: 1fr; gap: 2.5rem; }
      .purpose-visual { order: 2; }
      .purpose-copy { order: 1; }
    }
    @media (max-width: 768px) {
      :host { margin-bottom: calc(-5rem - env(safe-area-inset-bottom, 0px)); }
    }
    @media (prefers-reduced-motion: reduce) {
      .purpose-scale-beam { transform: rotate(0deg); }
      .flow-trace, .value-arc-trace, .lens-check-trace, .umbrella-arch-trace, .bridge-trace {
        stroke-dashoffset: 0;
      }
    }
  `],
})
export class LandingPageComponent {}
