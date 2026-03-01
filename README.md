# Realms2Riches Swarm

**The World's First Autonomous Virtual Software Company.**

Realms2Riches Swarm is a production-ready, multi-agent SaaS platform that allows anyone to hire, train, and manage an entire autonomous software workforce. Unlike traditional AI tools, the Swarm operates as a cohesive unit with specialized roles (CTO, PM, Engineer, Marketer, Legal) that collaborate in real-time, join voice meetings, and execute complex business goals from repository scans to outbound sales.

---

## 🚀 Key Features & Differentiators

- **Dual-Core Orchestrator**: High-availability blue/green backend with "Red-Team" core support for safe experimentation.
- **Sovereign Swarm Engine**: Advanced multi-agent orchestration featuring "Meeting Mode" where agents debate and finalize deliverables.
- **Real-Time Voice Barge-In**: Flagship meeting experience using ElevenLabs and Nvidia personas. Talk to your AI team, interrupt them, and redirect goals mid-sentence.
- **Contextual RAG & Memory**: Multi-tenant knowledge base using ChromaDB. Agents are trained on your specific docs, code, and URLs.
- **Automated Monetization**: Integrated Stripe licensing, affiliate engine, and a marketplace for specialized agent role-packs.
- **Professional Outreach**: Compliant, high-scale email outreach via Gmail API with automated legal footers and unsubscribe management.
- **Autonomous Compliance**: Legal agents that scan your repo and generate real-time ToS and Privacy Policies.

---

## 🏗️ Core Architecture

```
├── backend/
│   ├── core_primary/      # Main API Gateway (FastAPI)
│   ├── core_secondary/    # Red-Team / Fallback Core
│   ├── shared/            # Common models, RAG, Swarm Engine, Tools
│   └── worker/            # Background task processing
├── frontend/
│   ├── marketing-site/    # Next.js (Vercel-ready)
│   └── app-dashboard/     # Management UI
├── scripts/               # Self-healing, Probes, Health checks
└── legal/                 # AI-generated, human-auditable legal docs
```

---

## 🛠️ Setup & Installation

### 1. Prerequisites
- Docker & Docker Compose
- Node.js (v18+)
- Python 3.11+
- API Keys: Groq, Stripe, ElevenLabs, Google Cloud (Gmail API)

### 2. Environment Configuration
Copy `.env.example` to `.env.prod` and fill in your credentials:
```bash
cp .env.example .env.prod
```

### 3. Launch the Stack
Run the universal launcher to boot Docker services, frontends, and initialize the database:
```powershell
./launch_all.ps1
```

---

## 🧪 Testing

We maintain a 90%+ critical path coverage.
- **Backend**: `pytest tests/backend`
- **Full Cycle**: `python scripts/full_cycle_test.py` (Simulates a full user signup-to-task-execution journey)
- **Health**: `python scripts/healthcheck_backend.py`

---

## 🌐 Production Deployment

### Frontend (Vercel)
The `marketing-site` and `app-dashboard` are optimized for Vercel. Ensure `NEXT_PUBLIC_BACKEND_URL` is set to your LB Gateway.

### Backend (Docker + ngrok for local webhook testing)
1. Deploy the `backend/infra/docker-compose.yml` to your cloud provider (AWS, GCP, DigitalOcean).
2. For local webhook testing (Stripe/Gmail), use ngrok:
   ```bash
   ngrok http 80
   ```
3. Update `STRIPE_WEBHOOK_SECRET` and Google Callback URLs with your ngrok address.

---

## 📖 Documentation
- [Showcase & Capabilities](/showcase)
- [Operations Runbook](docs/ops_runbook.md)
- [Developer Guide](docs/dev_runbook.md)
- [Security & Compliance](docs/security_and_compliance.md)
- [Investor One-Pager](docs/investor_onepager.md)

---

© 2026 Realms2Riches. Built for the future of work.
