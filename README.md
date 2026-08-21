# 🎁 GiftAdvisor: Multi-Agent Gift Recommendation Engine with Google ADK

[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![Google ADK](https://img.shields.io/badge/Google%20ADK-2.7.0-green.svg)](https://github.com/google/agent-development-kit)
[![Gemini](https://img.shields.io/badge/Gemini-3.1--flash--lite-orange.svg)](https://ai.google.dev/)
[![Cloud Run](https://img.shields.io/badge/Google%20Cloud%20Run-Deployed-4285F4.svg)](https://cloud.google.com/run)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> An intelligent, personalized gift recommendation engine built with **Google Agent Development Kit (ADK)**, **Gemini (`gemini-3.1-flash-lite`)**, and **FastAPI**, deployed on **Google Cloud Run** with zero-cost idle scaling.

---

## 🌐 Live Demo & Deployment

- 🚀 **Live Cloud Run App**: [https://gift-advisor-1008832068452.us-central1.run.app](https://gift-advisor-1008832068452.us-central1.run.app)
- 🐙 **GitHub Repository**: [https://github.com/inusha-thathsara/Multi-Agent-Gift-Idea-Generator-with-Google-ADK](https://github.com/inusha-thathsara/Multi-Agent-Gift-Idea-Generator-with-Google-ADK)

---

## 🏛️ Multi-Agent Architecture

GiftAdvisor uses a **Sequential Multi-Agent Architecture** to decompose the gift-finding problem into three dedicated cognitive steps:

```mermaid
flowchart LR
    User([User Prompt & Budget]) --> A1[1. Profile Analyzer Agent]
    A1 -- recipient_profile --> A2[2. Idea Finder Agent]
    A2 -- candidate_gift_ideas --> A3[3. Budget Filter Agent]
    A3 -- final_gift_recommendations --> Out([Curated Gift Report])

    subgraph ADK [Google ADK SequentialAgent Pipeline]
        A1
        A2
        A3
    end
```

### The 3 Core Agents

| Agent | Responsibility | Session State Input | Session State Output |
| :--- | :--- | :--- | :--- |
| **1. Profile Analyzer** | Evaluates recipient background, lifestyle, relationship, occasion, and extracts explicit **anti-preferences** (what to avoid). | Raw user input | `recipient_profile` |
| **2. Idea Finder** | Brainstorms 6–10 creative, distinct candidate gifts across multiple categories with realistic market prices. | `{recipient_profile}` | `candidate_gift_ideas` |
| **3. Budget Filter** | Audits candidate prices against the user's hard budget limit, eliminates overpriced items, provides budget alternatives, and curates ranked recommendations in tiered groupings. | `{candidate_gift_ideas}`, `{budget_limit}`, `{currency}` | `final_gift_recommendations` |

---

## ✨ Features

- 🧠 **Google ADK Orchestration**: Built using `LlmAgent`, `SequentialAgent`, and `InMemorySessionService`.
- 💰 **Strict Budget Guarantee**: Identifies out-of-budget items and provides affordable direct alternatives.
- 🎨 **Consumer Glassmorphism UI**: Dark-mode visual interface with 1-click preset profiles, dynamic budget slider, and real-time agent thought process tracking.
- 📋 **1-Click Export Suite**:
  - 📋 Copy full curated report to Clipboard
  - 📥 Download formatted Markdown (`.md`)
  - 💾 Download raw structured JSON (`.json`)
  - 🖨️ Print or Save as PDF
- ⚡ **Cloud Run Optimized**: Configured with `min-instances=0` for scale-to-zero ($0.00 idle cost) and sub-second response latency with `gemini-3.1-flash-lite`.
- 💻 **Dual Interfaces**: Interactive Web UI + Rich Terminal CLI.

---

## 🚀 Quickstart & Local Setup

### 1. Clone & Setup Virtual Environment

```bash
git clone https://github.com/inusha-thathsara/Multi-Agent-Gift-Idea-Generator-with-Google-ADK.git
cd Multi-Agent-Gift-Idea-Generator-with-Google-ADK

# Create and activate virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env`:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
DEFAULT_MODEL=gemini-3.1-flash-lite
PORT=8000
HOST=127.0.0.1
DEBUG_MODE=false
```

---

## 💻 Running the Application

### Option A: Modern Web Dashboard (Recommended)

Start the FastAPI application:
```bash
python web_app.py
```
Open **[http://127.0.0.1:8000](http://127.0.0.1:8000)** in your browser.

### Option B: Interactive Rich CLI Runner

Run the interactive terminal interface:
```bash
python main.py
```

Or pass arguments directly:
```bash
python main.py \
  --recipient "29yo sister who loves specialty pour-over coffee and houseplants, but hates clutter" \
  --occasion "Birthday" \
  --relationship "Sister" \
  --budget 45.0 \
  --currency USD \
  --export markdown
```

---

## 🐳 Docker & Google Cloud Run Deployment

### Local Docker Build & Run
```bash
# Build the container image
docker build -t gift-advisor .

# Run container locally on port 8080
docker run -p 8080:8080 -e GOOGLE_API_KEY="your_api_key" gift-advisor
```

### Deploy to Google Cloud Run
Create an `env.yaml` file (use `env.example.yaml` as reference):
```yaml
GOOGLE_API_KEY: "your_gemini_api_key"
GEMINI_API_KEY: "your_gemini_api_key"
DEFAULT_MODEL: "gemini-3.1-flash-lite"
GOOGLE_GENAI_USE_VERTEXAI: "false"
```

Deploy with scale-to-zero:
```bash
gcloud run deploy gift-advisor \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --min-instances 0 \
  --max-instances 10 \
  --memory 512Mi \
  --cpu 1 \
  --env-vars-file env.yaml
```

---

## 🧪 Running Automated Tests

Run the full pytest suite to verify schemas, agent definitions, and runner orchestrations:

```bash
pytest tests/ -v
```

---

## 📁 Project Structure

```
.
├── gift_advisor/
│   ├── __init__.py
│   ├── config.py                 # Configuration and environment loaders
│   ├── schemas.py                # Pydantic data models for profile, ideas & reports
│   ├── runner.py                 # ADK Runner & InMemorySessionService orchestrator
│   └── agents/
│       ├── __init__.py
│       ├── profile_analyzer.py   # Agent 1: Persona & anti-preferences extraction
│       ├── idea_finder.py        # Agent 2: Creative brainstormer & price estimator
│       ├── budget_filter.py      # Agent 3: Budget auditor, filter & ranked curator
│       └── pipeline.py           # SequentialAgent pipeline orchestration
├── static/
│   ├── index.html                # Consumer-friendly glassmorphism dashboard
│   ├── styles.css                # CSS design system & print styles
│   ├── app.js                    # UI interactivity & export generators
│   └── favicon.svg               # Vector brand favicon
├── tests/
│   ├── test_schemas.py           # Pydantic validation tests
│   ├── test_agents.py            # Agent assembly tests
│   └── test_runner.py            # ADK runner tests
├── Dockerfile                    # Production container specification
├── env.example.yaml              # Cloud Run environment variables template
├── .env.example                  # Local environment template
├── .dockerignore                 # Docker build exclusions
├── .gitignore                    # Git exclusions
├── main.py                       # Rich CLI interface
├── web_app.py                    # FastAPI server
├── requirements.txt              # Production dependencies
├── pyproject.toml                # Project metadata
└── README.md                     # Documentation
```

---

## 📄 License

This project is licensed under the **MIT License**.
