import os
import requests
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

load_dotenv()
TIMEOUT = 8  # seconds

WEATHER_CODES = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 51: "light drizzle", 61: "light rain", 63: "moderate rain",
    65: "heavy rain", 80: "rain showers", 95: "thunderstorm",
}

def _get(url, params=None):
    """Single place for HTTP calls and error handling."""
    try:
        r = requests.get(url, params=params, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json(), None
    except requests.exceptions.Timeout:
        return None, "The service took too long to respond. Try again shortly."
    except requests.exceptions.ConnectionError:
        return None, "Could not reach the service. Check your connection or try later."
    except requests.exceptions.HTTPError as e:
        return None, f"The service returned an error (HTTP {e.response.status_code})."
    except ValueError:
        return None, "The service returned an unreadable response."

@tool
def get_current_weather(city: str) -> str:
    """Get the current weather for a city. Input is a city name like 'Abuja' or 'London'."""
    geo, err = _get("https://geocoding-api.open-meteo.com/v1/search",
                    {"name": city, "count": 1})
    if err:
        return f"Weather lookup failed: {err}"
    if not geo.get("results"):
        return f"I could not find a location called '{city}'. Check the spelling."
    place = geo["results"][0]
    data, err = _get("https://api.open-meteo.com/v1/forecast", {
        "latitude": place["latitude"], "longitude": place["longitude"],
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
    })
    if err:
        return f"Weather lookup failed: {err}"
    c = data["current"]
    desc = WEATHER_CODES.get(c["weather_code"], "unspecified conditions")
    return (f"{place['name']}, {place.get('country', '')}: {c['temperature_2m']} degrees C, "
            f"{desc}, humidity {c['relative_humidity_2m']}%, "
            f"wind {c['wind_speed_10m']} km/h (as of {c['time']}).")

@tool
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert an amount between currencies using 3-letter ISO codes, e.g. USD to NGN."""
    base, target = from_currency.upper().strip(), to_currency.upper().strip()
    data, err = _get(f"https://open.er-api.com/v6/latest/{base}")
    if err:
        return f"Currency lookup failed: {err}"
    if data.get("result") != "success":
        return f"'{base}' is not a valid or supported currency code."
    rate = data["rates"].get(target)
    if rate is None:
        return f"'{target}' is not a valid or supported currency code."
    return (f"{amount:,.2f} {base} = {amount * rate:,.2f} {target} "
            f"(rate {rate}, updated {data['time_last_update_utc']}).")

TOOLS = [get_current_weather, convert_currency]

def build_agent():
    llm = ChatGoogleGenerativeAI(model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), temperature=0)
    return create_agent(
        llm, TOOLS,
        system_prompt=("You answer questions about current weather and currency "
                       "exchange. Always use a tool for live data. If a tool returns "
                       "an error, explain it plainly and suggest a fix. Never invent "
                       "numbers. If a question is outside weather or currency, say so."),
    )

def ask(agent, question: str) -> str:
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return result["messages"][-1].text

if __name__ == "__main__":
    agent = build_agent()
    while True:
        q = input("Ask (or 'quit'): ").strip()
        if q.lower() in {"quit", "exit"}:
            break
        print(ask(agent, q), "\n")
