# 🏦 ComplaintAI — Financial Services Complaint Management System

> **UMD Agentic AI Challenge 2026** · Financial Services Track

An agentic AI system that automatically classifies, analyzes, routes, and resolves customer financial complaints using a multi-agent pipeline powered by Claude.

---

## 🎥 Demo

![System Architecture](docs/architecture.png)

**Pipeline:** Customer Complaint → Classifier Agent → Root Cause Agent → Routing Agent → Resolution Agent → Complete Analysis

---

## ✨ Features

| Feature | Description |
|---|---|
| 🏷️ **Smart Classification** | Classifies by product, issue type, severity (low/medium/high/critical), and compliance risk |
| 🔍 **Root Cause Analysis** | Identifies primary causes, contributing factors, and systemic patterns |
| 📬 **Intelligent Routing** | Routes to correct internal team with SLA and priority assignment |
| 🛠️ **Resolution Planning** | Generates regulatory-compliant customer responses and remediation steps |
| 📊 **Live Dashboard** | Real-time metrics: severity distribution, team routing, top issues |
| 🌐 **Real CFPB Data** | Connects to the public CFPB Consumer Complaint Database |
| ⚖️ **Explainable AI** | Every decision includes reasoning for regulatory auditability |

---

## 🏗️ Architecture

```
Customer Complaint Input
        │
        ▼
┌─────────────────────┐
│  Orchestrator Agent │  ← coordinates the pipeline
└─────────────────────┘
   │        │        │        │
   ▼        ▼        ▼        ▼
Classifier  Root   Router  Resolution
 Agent     Cause   Agent    Agent
           Agent
   │        │        │        │
   └────────┴────────┴────────┘
                │
                ▼
       ComplaintAnalysis
   (JSON with full reasoning)
```

### Agents

- **ClassifierAgent** — Classifies product, issue, severity (critical/high/medium/low), compliance risk (severe → minimal), confidence score
- **RootCauseAgent** — Identifies primary cause, contributing factors, systemic issue detection, pattern indicators
- **RoutingAgent** — Assigns primary team, priority (P1–P5), SLA hours, escalation flag, secondary teams to CC
- **ResolutionAgent** — Generates immediate steps, remediation plan, CFPB-compliant customer response letter, preventive recommendations

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- An [Anthropic API key](https://console.anthropic.com)

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/complaint-ai.git
cd complaint-ai
```

### 2. Set up the backend

```bash
cd backend
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
pip install -r requirements.txt
```

### 3. (Optional) Download real CFPB data

```bash
python ../scripts/download_data.py --size 200
```

### 4. Test the pipeline

```bash
cd backend
python ../scripts/test_pipeline.py
```

### 5. Start the backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

API docs available at: http://localhost:8000/docs

### 6. Start the frontend

```bash
cd frontend
npm install
npm start
```

App available at: http://localhost:3000

---

## 🐳 Docker (Recommended)

```bash
# Copy and fill in your API key
cp .env.example .env
# Edit .env: ANTHROPIC_API_KEY=sk-ant-...

# Build and run everything
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## 📡 API Reference

### Analyze a Complaint
```http
POST /complaints/analyze
Content-Type: application/json

{
  "narrative": "I noticed unauthorized charges on my credit card...",
  "product": "Credit card",
  "state": "CA"
}
```

**Response:**
```json
{
  "complaint_id": "A1B2C3",
  "classification": {
    "product": "Credit card",
    "issue": "Unauthorized transaction",
    "severity": "high",
    "compliance_risk": "moderate",
    "confidence": 0.94,
    "reasoning": "..."
  },
  "root_cause": { "primary_cause": "...", "systemic_issue": false, ... },
  "routing": { "primary_team": "Fraud & Security", "sla_hours": 8, ... },
  "resolution": { "immediate_steps": [...], "customer_response": "...", ... },
  "processing_time_ms": 12430
}
```

### Other Endpoints
| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | System health check |
| POST | `/complaints/batch` | Process up to 20 complaints |
| GET | `/metrics` | Aggregated performance metrics |
| GET | `/metrics/recent` | Recent complaints summary |
| GET | `/demo/complaints` | Sample complaints for testing |
| GET | `/demo/cfpb-sample` | Live CFPB data sample |

---

## 📊 Metrics & Explainability

The system tracks:
- **Accuracy** — Classification confidence scores per complaint
- **Fairness** — Severity and compliance risk distributions across states/products
- **Resolution Quality** — SLA compliance, escalation rates
- **Performance** — Processing time per complaint, systemic issue detection rate

Every agent decision includes a `reasoning` field for full regulatory auditability.

---

## 📁 Project Structure

```
complaint-ai/
├── backend/
│   ├── agents/
│   │   ├── base_agent.py          # Base Claude API client
│   │   ├── classifier_agent.py    # Product/issue/severity classifier
│   │   ├── root_cause_agent.py    # Root cause analyzer
│   │   ├── routing_agent.py       # Team routing logic
│   │   ├── resolution_agent.py    # Resolution plan generator
│   │   └── orchestrator.py        # Pipeline coordinator
│   ├── models/
│   │   └── schemas.py             # Pydantic data models
│   ├── utils/
│   │   ├── cfpb_loader.py         # CFPB data fetcher
│   │   └── metrics.py             # Metrics tracker
│   ├── data/                      # CFPB complaint CSVs (gitignored)
│   ├── main.py                    # FastAPI app
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── AnalyzePage.js     # Main complaint submission UI
│   │   │   └── DashboardPage.js   # Metrics dashboard
│   │   ├── components/
│   │   │   └── AnalysisResult.js  # Result display component
│   │   ├── utils/api.js           # API client
│   │   ├── App.js
│   │   └── App.css
│   ├── public/index.html
│   ├── package.json
│   └── Dockerfile
├── scripts/
│   ├── download_data.py           # CFPB data downloader
│   └── test_pipeline.py           # Integration test
├── docker-compose.yml
└── README.md
```

---

## 🔧 Configuration

| Variable | Default | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | required | Your Anthropic API key |
| `MODEL_NAME` | `claude-sonnet-4-20250514` | Claude model to use |
| `MAX_TOKENS` | `2048` | Max tokens per agent call |

---

## 📜 Data Source

Real complaint data from the [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) — a public dataset of financial complaints submitted to the Consumer Financial Protection Bureau.

---

## 🏫 Team

Built for the **2026 UMD Agentic AI Challenge** — Financial Services track.

---

## 📄 License

MIT
