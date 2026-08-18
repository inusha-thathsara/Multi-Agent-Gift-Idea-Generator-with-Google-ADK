# 🎁 Multi-Agent Gift Idea Generator with Google ADK

A multi-agent gift recommendation and budget auditing system built with **Google Agent Development Kit (ADK)** and **Gemini**.

---

## 🏛️ Multi-Agent Architecture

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

### Agent Roles & State Passing
1. **Profile Analyzer Agent (`profile_analyzer`)**:
   - Analyzes raw notes about the recipient, extracts relationship context, occasion, lifestyle preferences, and strictly highlights anti-preferences (e.g. "dislikes clutter", "avoid electronics", "vegan").
   - Outputs: `recipient_profile` in session state.
2. **Idea Finder Agent (`idea_finder`)**:
   - Ingests `{recipient_profile}` and brainstorms 6–10 creative, varied gift concepts across multiple categories (experiences, artisanal items, books, everyday upgrades) with realistic market price estimates.
   - Outputs: `candidate_gift_ideas` in session state.
3. **Budget Filter Agent (`budget_filter`)**:
   - Ingests `{candidate_gift_ideas}`, `{budget_limit}`, and `{currency}`.
   - Audits each item against the budget ceiling, eliminates expensive items (providing affordable alternatives), categorizes remaining items into budget tiers (Budget-Friendly, Sweet Spot, Max Value), and curates top ranked recommendations with buying links and pro tips.
   - Outputs: `final_gift_recommendations` in session state.

---

## 🚀 Getting Started

### 1. Installation

Clone or open the project directory and install requirements:
```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and provide your Google GenAI / Gemini API key:
```bash
cp .env.example .env
```
Inside `.env`:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
DEFAULT_MODEL=gemini-2.0-flash
```

---

## 💻 Usage

### Option A: Interactive Rich CLI Runner
Run the interactive CLI with spinners and formatted panels:
```bash
python main.py
```

Or pass command-line arguments directly:
```bash
python main.py --recipient "29yo sister who loves specialty pour-over coffee and plants, but hates clutter" --budget 45 --currency USD
```

### Option B: Modern Web Dashboard
Launch the FastAPI web server:
```bash
python web_app.py
```
Then navigate to `http://127.0.0.1:8000` to interact with the visual dashboard, explore presets, adjust the budget slider, and inspect each agent's thoughts in real time.

---

## 🧪 Running Tests

Execute the automated test suite:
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
│   ├── schemas.py                # Pydantic data schemas
│   ├── runner.py                 # ADK Runner and session orchestrator
│   └── agents/
│       ├── __init__.py
│       ├── profile_analyzer.py   # Agent 1: Persona extraction
│       ├── idea_finder.py        # Agent 2: Creative brainstormer
│       ├── budget_filter.py      # Agent 3: Budget auditor & curator
│       └── pipeline.py           # SequentialAgent pipeline definition
├── static/
│   ├── index.html                # Responsive web app UI
│   ├── styles.css                # Glassmorphism dark-theme styling
│   └── app.js                    # Dynamic pipeline tracker and UI logic
├── tests/
│   ├── test_schemas.py           # Data schema tests
│   ├── test_agents.py            # ADK Agent definition tests
│   └── test_runner.py            # Session and runner execution tests
├── main.py                       # Rich CLI interface
├── web_app.py                    # FastAPI server
├── requirements.txt              # Project dependencies
├── pyproject.toml                # Project package configuration
└── README.md                     # Documentation
```
