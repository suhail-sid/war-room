# Multi-Agent War Room System

Production-ready system for data-driven product launch decisions.

## Quick Start

```bash
# 1. Setup
cd war-room-system
cp .env.example .env
# Optional: Add OPENAI_API_KEY if using LLM mode

# 2. Install dependencies  
pip install -r requirements.txt

# 3. Run
python src/main.py
```

## Decision Modes

The system supports **two decision modes**:

### Algorithm Mode (Default) - Recommended
- **Fast**: < 1 second execution
- **Free**: No API costs
- **Reliable**: Deterministic, production-ready
- **Setup**: No API key required

### LLM Mode - Optional
- **AI-Enhanced**: Uses OpenAI GPT-4
- **Setup**: Requires OPENAI_API_KEY in `.env`
- **Cost**: ~$0.03 per run

**To switch modes:** Edit `config.py` line 10:
```python
USE_LLM = False  # Algorithm mode (default)
USE_LLM = True   # LLM mode (GPT-4)

## Architecture

- **PM Agent**: User impact & success criteria
- **Analyst Agent**: Quantitative analysis
- **Marketing Agent**: Brand & perception
- **Risk Agent**: Challenge assumptions & identify risks
- **Orchestrator**: Coordinates & decides

## Output

- `output/decision.json` - Full analysis
- `output/decision.yaml` - Human-readable

## Data

Mock 14-day metrics showing concerning trends:
- Crash rate: 0.8% → 4.3% 
- Retention: 58.7% → 47.9%  
- Latency: 245ms → 425ms 
- Adoption: 12.3% → 32.4% 

40 user feedback entries with mixed sentiment.

## Decisions

- **PROCEED**: All systems go
- **PAUSE**: Address issues first
- **ROLL_BACK**: Critical problems detected

The system will likely recommend PAUSE or ROLL_BACK based on
the concerning metric trends and negative feedback.
