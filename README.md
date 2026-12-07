cat > README.md << 'EOF'
# Real-Time Information Assistant

A LangChain agent that answers plain-language questions about current weather and currency exchange rates. It picks the right tool, calls a public API, and returns a clear answer.

## Features
- Two tools: `get_current_weather` (Open-Meteo) and `convert_currency` (open.er-api.com)
- Neither data API needs a key
- Handles invalid locations, invalid currency codes, timeouts, connection failures and HTTP errors
- API key kept in `.env`, never in the code

## Setup
```bash
git clone https://github.com/YOUR-USERNAME/realtime-info-assistant.git
cd realtime-info-assistant
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash. On Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Open `.env` and add your free Google AI Studio key (aistudio.google.com/apikey).

## Usage
```bash
python assistant.py     # interactive questions
python run_tests.py     # runs 5 sample questions and 4 error cases, writes to evidence/
```

## Example questions
- What is the weather in Abuja right now?
- How much is 250 USD in Nigerian naira?
- Convert 100 EUR to GBP.
- What's the temperature in Lagos, and how much is 50 GBP in NGN?

## Project structure
- `assistant.py`: tools and agent
- `run_tests.py`: test runner
- `evidence/sample_responses.md`: five questions and answers
- `evidence/error_handling.md`: error cases
- `LIMITATIONS.md`: API limitations and risks
- `.env.example`: template for the key
EOF