# ✈️ Travel Planner Agent

An agentic AI travel planner that builds complete, budget-aware trip plans from a single sentence such as *"Plan a trip to Ella for 5 days"*. It combines an LLM with live tools for places, weather, currency conversion and expense calculation, and runs entirely on **free-tier services**.

Built with **LangGraph**, **FastAPI** and **Streamlit**.

---

## Features

- **Agentic workflow:** a LangGraph ReAct-style agent decides which tools to call and writes the final plan from the results.
- **Complete plans:** day-by-day itinerary, hotels, attractions, restaurants, activities, transportation, weather, cost breakdown and per-day budget. It offers a standard plan and an off-beat plan.
- **Live place data:** attractions, restaurants, activities and transport from OpenStreetMap through the [Geoapify Places API](https://www.geoapify.com/), with automatic fallback to [Tavily](https://tavily.com/) web search.
- **Weather:** current conditions and forecast from OpenWeatherMap.
- **Dual-currency pricing:** every price is shown in the destination's local currency and in LKR (for example, `MYR 120 (≈ LKR 8,400)`).
- **Expense tools:** hotel totals, trip totals and daily budgets are calculated by tools, not guessed by the model.
- **Travel-only scope:** off-topic questions (cooking, coding and so on) are politely refused, and nothing is saved for them.
- **Markdown export:** each plan is saved to `./output/` and can be downloaded from the UI.
- **Swappable LLM provider:** Groq (default) or OpenAI, set in `config.yaml`.

## Architecture

```mermaid
flowchart LR
    U[User] --> S[Streamlit UI]
    S -->|HTTP| A[FastAPI backend]
    A --> G[LangGraph agent]
    G <--> L[LLM: Groq / OpenAI]
    G --> T{Tools}
    T --> P[Place search<br/>Geoapify, fallback Tavily]
    T --> W[Weather<br/>OpenWeatherMap]
    T --> C[Currency<br/>ExchangeRate-API]
    T --> E[Expense calculator]
    G --> A
    A --> M[(Markdown plan in ./output)]
```

The agent loop: the model reads the request and system prompt, calls tools (in parallel where possible), receives the results, and repeats until it can write the final plan.

## Tech stack

| Layer | Technology |
|---|---|
| Agent orchestration | LangGraph, LangChain |
| LLM | Groq (`openai/gpt-oss-120b` recommended) or OpenAI |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| Places | Geoapify (OpenStreetMap data), Tavily fallback |
| Weather | OpenWeatherMap |
| Currency | ExchangeRate-API |
| Packaging | uv |

## Project structure

```
Trip_planner_agent/
├── agent/
│   └── agentic_workflow.py        # LangGraph graph builder
├── tools/
│   ├── place_search_tool.py       # attractions, restaurants, activities, transport
│   ├── weather_info_tool.py       # current weather and forecast
│   ├── expense_calculator_tool.py # hotel cost, totals, daily budget
│   └── currency_conversion_tool.py
├── utils/
│   ├── model_loader.py            # LLM provider loader
│   ├── place_info_search.py       # Geoapify and Tavily clients
│   ├── weather_info.py
│   ├── expense_calculator.py
│   ├── currency_converter.py
│   └── save_to_document.py        # Markdown export
├── prompt_library/
│   └── prompt.py                  # system prompt and scope rules
├── config/
│   └── config.yaml                # model provider and settings
├── main.py                        # FastAPI backend
├── app.py                         # Streamlit frontend
└── output/                        # saved plans (git-ignored)
```

## Getting started

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (or pip)
- API keys (all have free tiers, see below)

### 1. Clone and install

```bash
git clone https://github.com/Ramithpesala/Travel_planner_agent.git
cd Travel_planner_agent
uv sync
```

### 2. Configure environment variables

Create a `.env` file in the project root. **Never commit it.**

```dotenv
GROQ_API_KEY=your_groq_key
GEOAPIFY_API_KEY=your_geoapify_key
TAVILY_API_KEY=your_tavily_key
OPENWEATHERMAP_API_KEY=your_openweathermap_key
EXCHANGE_RATE_API_KEY=your_exchangerate_api_key
# Optional, only if you use the OpenAI provider
OPENAI_API_KEY=your_openai_key
```

| Service | Used for | Get a key |
|---|---|---|
| Groq | LLM inference | console.groq.com |
| Geoapify | Places search and geocoding | myprojects.geoapify.com |
| Tavily | Web-search fallback | tavily.com |
| OpenWeatherMap | Weather | openweathermap.org/api |
| ExchangeRate-API | Currency rates | exchangerate-api.com |

### 3. Choose the model

Edit `config/config.yaml`:

```yaml
llm:
  openai:
    provider: "openai"
    model_name: "o4-mini"

  groq:
    provider: "groq"
    model_name: "openai/gpt-oss-120b"
    max_tokens: 1500
```

### 4. Run

Start the backend:

```bash
uv run uvicorn main:app --reload --port 8000
```

Start the frontend in a second terminal:

```bash
uv run streamlit run app.py
```

Open http://localhost:8501 and try: *"Plan a 5 day trip to Kuala Lumpur"*.

## API

`POST /query`

```json
{ "question": "Plan a trip to Ella for 5 days" }
```

Response:

```json
{
  "answer": "# ... full plan in Markdown ...",
  "saved_file": "./output/AI_Trip_Planner_2026-11-30_14-30-00.md",
  "is_travel_plan": true
}
```

Off-topic questions return `is_travel_plan: false` and `saved_file: null`.

## Free-tier limits

This project is designed to run for free, so keep these limits in mind:

- **Groq free plan:** requests per minute, tokens per minute (about 8K for `gpt-oss-120b`) and tokens per day are limited. Keep tool output and `max_tokens` modest. Check your organisation's current limits at console.groq.com/settings/limits.
- **Geoapify free plan:** 3,000 credits per day. Attribution is required (see below).
- **OpenStreetMap data** has no ratings or popularity data and coverage varies by region, so results are sorted by distance, not by "top rated".

Adding a payment method on Groq unlocks higher limits if you outgrow the free tier.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| `429 rate_limit_exceeded` on output tokens | Lower `max_tokens` in `config.yaml`, or pick a model with a higher limit |
| `413 Request too large` | Prompt plus tool results exceed tokens per minute. Reduce the Geoapify `limit` or shorten the prompt |
| Geoapify `401 Unauthorized` | Wrong or missing `GEOAPIFY_API_KEY`. The query parameter must be `apiKey` |
| Agent never calls place tools | Use a stronger tool-calling model, and check the "Tool usage" section of the system prompt |
| Prices shown in USD | Confirm the "Currency rules" section is in `prompt.py` |

## Roadmap

- [ ] Streaming responses to the UI
- [ ] Caching of place and weather lookups
- [ ] Ratings and photos through an optional Foursquare integration
- [ ] User-selectable home currency
- [ ] Docker support and deployment guide

## Attribution

- Place data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, served by [Geoapify](https://www.geoapify.com/). If you display place data in a public app, include "Powered by Geoapify" and the OpenStreetMap credit.
- AI-generated plans can contain mistakes. Always verify prices, opening hours and travel requirements before you travel.
