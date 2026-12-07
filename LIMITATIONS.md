cat > LIMITATIONS.md << 'EOF'
# API Limitations and Risks

## Open-Meteo (weather)
- The free tier is for non-commercial use and has a daily request limit.
- The geocoding step takes the first match. A name like "Springfield" or "Georgetown" can resolve to the wrong place.
- Weather data is a model estimate for a grid point, not a reading from a station at the exact address.

## open.er-api.com (currency)
- Rates update about once a day. They are not live market rates and are not suitable for trading or payments.
- Free use requires attribution and has rate limits.

## Assistant risks
- The language model can misread a question. For example, "dollars" could mean USD, CAD or AUD.
- Each question sends text to Google's Gemini API. Do not enter private data.
- The free Gemini tier has rate limits, so rapid questions can return a 429 error.
- There are no retries or caching for the weather and currency calls. Repeated requests could hit rate limits.
- None of the three services has an uptime guarantee. The assistant returns an error message during an outage but cannot work around it.
EOF