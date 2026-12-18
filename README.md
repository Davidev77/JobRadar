# JobRadar

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Supabase-3ECF8E?logo=supabase&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)
![Telegram](https://img.shields.io/badge/Alertas-Telegram-26A5E4?logo=telegram&logoColor=white)
![Costo](https://img.shields.io/badge/Costo%20operativo-%240-success)

> **Pipeline ETL en producción que cada día extrae vacantes remotas de Backend y Data para Colombia y LATAM, las filtra y puntúa según mi perfil, y me envía por Telegram solo las nuevas que valen la pena. Corre 100 % en la nube, sin servidores y a costo cero.**

<p align="center">
  <img src="assets/telegram-alert.png" alt="Alerta real de JobRadar en Telegram" width="360">
  <br>
  <em>Alerta real recibida en Telegram</em>
</p>

---

## Por qué existe JobRadar

**Buscar trabajo no debería ser otro trabajo.**

Cada día, miles de personas hacen lo mismo: abren cinco páginas distintas, filtran a mano, descartan lo que no encaja y, después de horas, descubren que la mitad de las ofertas ya las habían visto ayer. Todo ese esfuerzo para encontrar, con suerte, una o dos vacantes que realmente valen la pena.

Mientras tanto, las mejores oportunidades se publican, reciben cientos de postulaciones y desaparecen. **Quien llega primero tiene ventaja**, y quien pierde el tiempo buscando llega tarde.

**JobRadar le da la vuelta a eso.** En lugar de que tú vayas a buscar las vacantes, ellas llegan a ti: una vez al día, directo a tu celular, solo las nuevas y solo las que encajan con tu perfil. Sin ruido, sin repetidas, sin ofertas de otro país o de otro nivel de experiencia.

| Antes | Con JobRadar |
|---|---|
| Revisar varios portales todos los días | Un mensaje al día con lo importante |
| Perder horas filtrando a mano | Solo ves lo que encaja contigo |
| Ver la misma oferta una y otra vez | Cada vacante te llega una sola vez |
| Enterarte tarde de las buenas oportunidades | Te enteras el mismo día que se publican |
| Depender de tu constancia y tu energía | Funciona solo, aunque estés ocupado o agotado |

Y lo mejor: **funciona sin costo y sin que tengas que encender nada**. Se ejecuta solo, todos los días, mientras tú te dedicas a lo que de verdad importa: prepararte y postularte.

Hoy está afinado para perfiles de Backend y Data en Colombia y LATAM, pero la idea es la misma para cualquier profesión, nivel o región: **que las oportunidades te encuentren a ti, y no al revés.**

## La solución

JobRadar automatiza el ciclo completo de **Extract → Transform → Load → Notify**:

1. **Extrae** vacantes de múltiples fuentes (GetOnBoard, GitLab, Kavak).
2. **Normaliza** respuestas heterogéneas a un esquema común.
3. **Puntúa y filtra** con un motor de reglas configurable.
4. **Persiste** el histórico en PostgreSQL sin duplicados.
5. **Notifica** por Telegram cada vacante aprobada **exactamente una vez**.

Todo se ejecuta solo, todos los días a las **4:00 PM (UTC-5)**, mediante GitHub Actions.

---

## Arquitectura

```mermaid
flowchart LR
    A[GetOnBoard] --> E
    B[GitLab] --> E
    C[Kavak] --> E
    E["Extractors<br/>Python + httpx"] --> S["Scoring Engine<br/>src/scoring.py"]
    S --> D[("Supabase<br/>PostgreSQL")]
    D --> N["Notifier<br/>Telegram Bot API"]
    G["GitHub Actions<br/>Cron diario"] -.dispara.-> E
```

### Motor de puntaje (`src/scoring.py`)

| Regla | Comportamiento |
|---|---|
| Seniority alto (Senior, Lead, Staff, Manager) | 🚫 Bloqueada |
| Roles Frontend / Full-Stack | 🚫 Bloqueada |
| Exclusiones geográficas | 🚫 Descarta vacantes remotas no elegibles para Colombia / LATAM |
| Modalidad remota válida para Colombia / LATAM | ⬆️ Prioriza |
| Afinidad de rol (Backend / Data) | ⬆️ Suma puntaje |

Solo las vacantes que superan el umbral definido llegan a Telegram.

---

## Decisiones técnicas

- **Arquitectura modular y extensible.** Cada extractor es independiente y transforma su fuente en un esquema común. Agregar una plataforma nueva no requiere tocar el flujo principal.
- **Reglas de negocio reconfigurables + recalificación masiva.** `scoring.py` concentra las reglas y `rescore.py` recalcula todo el histórico cuando cambian los criterios, sin volver a extraer datos.
- **Idempotencia de punta a punta.**
  - En base de datos: `ON CONFLICT (company_id, external_id) DO NOTHING` evita duplicados aunque el pipeline se ejecute varias veces.
  - En notificaciones: la columna `notified_at` garantiza que cada vacante se envíe una sola vez, incluso si un run falla a medias y se reintenta.
- **Costo operativo cero.** GitHub Actions (`cron: '0 21 * * *'`) + Supabase (capa gratuita) + Telegram Bot API. Sin servidores que mantener.
- **Gestión segura de credenciales.** `DATABASE_URL`, `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` viven en `.env` (local, fuera del repo) y en GitHub Secrets (CI/CD). Nunca en el código.

---

## Stack

| Capa | Tecnología |
|---|---|
| Lenguaje | Python 3.12 |
| Extracción HTTP / APIs | httpx |
| Base de datos | PostgreSQL (Supabase, con pooler) |
| Notificaciones | Telegram Bot API |
| Automatización / CI-CD | GitHub Actions |

---

## Estructura del proyecto

```text
JobRadar/
├── .github/workflows/
│   └── jobradar.yml          # Cron diario en GitHub Actions
├── assets/
│   └── telegram-alert.png    # Captura de una alerta real
├── src/
│   ├── database/
│   │   └── connection.py     # Conexión a PostgreSQL / Supabase
│   ├── extractors/           # Un extractor por plataforma
│   ├── main.py               # Orquestador del pipeline completo
│   ├── notifier.py           # Envío de alertas vía Telegram
│   ├── rescore.py            # Recálculo de puntajes sobre el histórico
│   └── scoring.py            # Reglas de filtrado y puntuación
├── .env.example              # Plantilla de variables de entorno
├── requirements.txt
└── README.md
```

---

## Puesta en marcha

### 1. Clonar e instalar

```bash
git clone https://github.com/Davidev77/JobRadar.git
cd JobRadar

python -m venv venv
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Linux / macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
```

```env
DATABASE_URL=postgresql://usuario:password@host:puerto/postgres
TELEGRAM_BOT_TOKEN=tu_token_de_botfather
TELEGRAM_CHAT_ID=tu_chat_id
```

### 3. Ejecutar

```bash
# Pipeline completo: extracción → scoring → persistencia → alerta
python -m src.main
```

### Comandos útiles

```bash
# Recalcular puntajes sobre las vacantes ya almacenadas
python -m src.rescore

# Enviar solo las alertas pendientes a Telegram
python -m src.notifier
```

### Despliegue en GitHub Actions

1. Haz un fork del repositorio.
2. En *Settings → Secrets and variables → Actions*, agrega `DATABASE_URL`, `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID`.
3. El workflow `jobradar.yml` se ejecutará automáticamente todos los días, o manualmente desde la pestaña *Actions*.

---

## Agregar una nueva fuente

1. Crea un módulo en `src/extractors/` que consuma la API de la plataforma.
2. Transforma cada vacante al esquema común (incluyendo `company_id` y `external_id`).
3. Registra el extractor en `src/main.py`.

El scoring, la deduplicación y las alertas funcionan sin cambios adicionales.

---

## Posibles mejoras

- [ ] Extractores para ATS adicionales (Ashby, Lever, Workable, etc)
- [ ] Dashboard en Power BI con tendencias semanales de tecnologías demandadas
- [ ] Pruebas unitarias del motor de scoring
- [ ] Logging estructurado y métricas por ejecución
- [ ] Contenerización con Docker

---

## Autor

[@Davidev77](https://github.com/Davidev77)

Sí te interesa colaborar abre un issue o escríbeme