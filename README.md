# Nawayah (نوايا) — Adaptive Behavior Change & Recovery Platform
### Future Health Digital Innovation Challenge — Abu Dhabi MVP

[![Lighthouse Performance](https://img.shields.io/badge/Lighthouse%20Performance-99-success)](lighthouse-report.json)
[![Lighthouse Accessibility](https://img.shields.io/badge/Lighthouse%20Accessibility-100-success)](lighthouse-report.json)
[![Backend Tests](https://img.shields.io/badge/Backend%20Tests-36%2F36%20Passing-brightgreen)](services/api/tests)
[![Frontend Tests](https://img.shields.io/badge/Frontend%20Tests-19%2F19%20Passing-brightgreen)](apps/web/tests)
[![Playwright E2E](https://img.shields.io/badge/Playwright%20E2E-Verified-blue)](apps/web/tests/e2e/aisha-journey.mjs)

---

## 🌟 Vision & Overview

**Nawayah (نوايا)** is an adaptive, culturally resonant behavior-change and recovery platform built for the UAE and Middle Eastern context. Unlike generic fitness apps that punish missed days with broken streaks and guilt-inducing alarms, Nawayah treats behavioral lapses as natural pauses.

The platform is powered by a **hybrid architecture**:
1. **Deterministic JITAI (Just-In-Time Adaptive Intervention) Rule Engine**: Evaluates real-time contextual signals (sleep quality, shift work, missed days, time constraints) and transparently adapts action sizes and states.
2. **Safe Conversational Coach**: An Arabic/English AI coach operating under strict clinical guardrails, deterministic fallbacks, and immediate red-flag symptom escalations.
3. **Outcomes & Equity Dashboard**: Measures sustained habit persistence, time-to-recovery, and equitable benefit across demographics and work patterns.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    subgraph Client["Next.js 14 App (Arabic RTL & English LTR)"]
        UI[Design System & Ember Core]
        Scrubber[Journey Scrubber: 10 Demo Steps]
        Vault[Consent Vault Sovereign Opt-In]
        Dash[Outcomes & Equity Dashboard]
    end

    subgraph API["FastAPI Gateway (Python 3.14)"]
        Router[API Endpoints & Middleware]
        Audit[Immutable Audit Logging]
    end

    subgraph Engines["Hybrid Intelligence Core"]
        JITAI[Transparent Rule Engine YAML]
        Guardrails[Safety & Clinical Escalation Detector]
        Coach[AI Coach Orchestrator & Deterministic Fallback]
    end

    subgraph Storage["Data & Cache Layer"]
        PG[(PostgreSQL + SQLAlchemy)]
        Redis[(Redis Streams / Cache)]
    end

    subgraph Clinical["Interoperability Layer"]
        FHIR[FHIR R4 Mock Adapter: Malaffi / Sahatna]
    end

    UI --> Router
    Scrubber --> Router
    Vault --> Router
    Dash --> Router

    Router --> JITAI
    Router --> Coach
    Coach --> Guardrails
    JITAI --> Storage
    Router --> Storage
    Router --> FHIR
    Router --> Audit
```

---

## 🚀 Quick Start & Setup

### Prerequisites
- Node.js 18+ (verified on Node 26)
- Python 3.11+ (verified on Python 3.14)
- Docker & Docker Compose (for PostgreSQL and Redis)

### Running the App
```bash
# 1. Clone & prepare environment
cp .env.example .env

# 2. Start PostgreSQL & Redis services via Docker
make docker-up

# 3. Seed demo data (Aisha 4-week scenario)
make seed

# 4. Start all services and launch web app at /ar
make demo
```

Or run frontend and backend independently:
```bash
# Frontend (Next.js)
cd apps/web
npm install
npm run build
npm start # runs on http://localhost:3000

# Backend (FastAPI)
cd services/api
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 👤 Aisha Demo Scenario Credentials

| Field | Demo Value |
|-------|------------|
| **Display Name** | عائشة (Aisha) |
| **Pseudonym ID** | `pseudo_aisha_riyadh_7f8a9b` |
| **Primary Goal** | Movement + Sleep regularity |
| **Context** | 34-year-old nurse working rotating night shifts in Abu Dhabi |
| **Default Language** | Arabic (`ar`) with complete RTL support |
| **Demo Arc** | 10-step scrubbable journey from onboarding → 4-day streak → sleep drop → 5-day lapse → gentle check-in → 5-minute comeback walk → full relighted recovery |

---

## 🔌 Key API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/users/me` | Fetch active user profile and pseudonym |
| `GET` | `/api/v1/consents` | List sovereign consent statuses per data source |
| `POST` | `/api/v1/consents/{source}` | Update/revoke consent independently |
| `GET` | `/api/v1/actions/candidates` | Fetch 3 right-sized candidate actions from library |
| `POST` | `/api/v1/state/evaluate` | Trigger JITAI rule engine state transition |
| `POST` | `/api/v1/coach/chat` | Send coach message with guardrails and fallback |
| `GET` | `/api/v1/recovery/checkin` | Fetch compassionate no-blame recovery check-in |
| `GET` | `/api/v1/metrics/outcomes` | Fetch persistence, adherence, and equity outcomes |
| `GET` | `/api/v1/demo/timeline` | Scrubbable 10-step demo timeline data |
| `GET` | `/api/v1/fhir/Patient/{id}` | Mock FHIR R4 Patient resource adapter |

---

## 🛡️ What is Real vs. Mocked

| Component | Status | Details |
|-----------|--------|---------|
| **JITAI Rules Engine** | **Real** | Python Pydantic engine evaluating YAML rules on real user metrics |
| **State Machine** | **Real** | All 9 behavioral states (`onboarding` to `maintenance`) with validated transition graph |
| **Clinical Escalation Detector** | **Real** | Regex & pattern detector for acute symptoms (chest pain, shortness of breath, suicidal ideation) in Arabic and English |
| **Safety Guardrails** | **Real** | Input moderation blocking prompt injections and clinical prescriptions |
| **Deterministic AI Fallback** | **Real** | Resilient localized coach responses ensuring 100% demo uptime without API keys |
| **Design System & Ember Core** | **Real** | Living SVG/CSS Ember with 9 states, zero red-shame styling, responsive from 390px to 1440px |
| **Aisha 4-Week Journey** | **Real** | Seeded 28-day chronologically coherent database records and transitions |
| **FHIR Adapter** | **Mock** | Synthesizes HL7 FHIR R4 resources conforming to Malaffi / Sahatna specs |
| **Cohort Data** | **Synthetic [Mock]** | 200 synthetic users generated for population-level equity metrics |
| **Push / SMS Provider** | **Mock** | Logged simulated notifications for demo environment |

---

## 💬 What to Say to Judges

> **"Nawayah proves that digital health can be compassionate without sacrificing clinical rigor.**
> 
> Rather than relying on an unconstrained LLM that could hallucinate dangerous medical advice, Nawayah uses a **transparent, rule-based JITAI behavior-state engine** to make all intervention decisions. Our AI coach only personalizes tone and provides empathetic explanations for approved candidate actions.
> 
> Crucially, when life happens and a user misses days—like Aisha working demanding hospital night shifts—**we never delete streaks or display punishing red alarms.** The intention ember gently dims, preserves best achievements, and offers micro-comeback actions.
> 
> Finally, our **built-in equity and outcomes dashboard** ensures health improvements benefit all demographics equally, aligning directly with the Abu Dhabi Department of Health’s vision for patient-centered digital wellness."

---

## 🧪 Testing & Verification

- **Backend Unit Tests**: 36/36 passed (`pytest services/api/tests/`)
- **Frontend Unit Tests**: 19/19 passed (`npm test` in `apps/web`)
- **Playwright E2E**: End-to-end user path verified in Arabic RTL with zero blame copy (`apps/web/tests/e2e/aisha-journey.mjs`)
- **Lighthouse Score**: **99** Performance, **100** Accessibility on `/ar`
- **Visual Verification**: 32 screenshots captured across 8 screens in 390px/1440px viewports in both Arabic and English.

