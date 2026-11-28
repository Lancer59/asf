---
name: wttr-in-weather-markdown
description: Fetches current weather information for a requested city from the wttr.in
  API and returns a Markdown-formatted weather summary.
---

## Purpose
Fetches current weather information for a requested city from the wttr.in API and returns a Markdown-formatted weather summary.

## Agent instructions
This skill fetches weather information for a requested city using the wttr.in HTTP API.

Inputs:
- city (string, required): Name of the city to retrieve weather data for.
- units (string, optional): Temperature units. Supported values: 'metric' or 'imperial'. Default is 'metric'.

Behavior:
- Send an HTTP GET request to wttr.in using the provided city.
- Request JSON output from wttr.in.
- Parse the current weather conditions.
- Return a JSON object with:
  - success (boolean)
  - city (string)
  - markdown (string): A Markdown-formatted weather report.
- If the request fails or the city is invalid, return success=false with an error message.

Output contract:
{
  "success": true,
  "city": "London",
  "markdown": "# Weather for London\n\n- Temperature: 18°C\n- Condition: Partly cloudy"
}

Error contract:
{
  "success": false,
  "error": "Unable to fetch weather data"
}

## Input contract
```json
{
  "city": {
    "type": "string",
    "required": true,
    "description": "Name of the city to retrieve weather data for"
  },
  "units": {
    "type": "string",
    "required": false,
    "default": "metric",
    "description": "Temperature unit system: metric or imperial"
  }
}
```

## Output contract
A useful result that fulfills the purpose of wttr-in-weather-markdown.

## Executable contract
The Python implementation must expose `run(inputs: dict)` and return the result. Helper functions are allowed, but `run` must call them as needed. Do not use `main()` or printed text as the skill result.
Runtime credentials are available through `from credentials import get_credential, CREDENTIALS` or directly as `get_credential(name)` and `CREDENTIALS`. Never hardcode credentials in source or ask users to put secrets in skill inputs.
