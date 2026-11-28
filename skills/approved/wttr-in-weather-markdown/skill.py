import json
import urllib.parse
import urllib.request


def _build_markdown(city, current):
    temp_c = current.get('temp_C', 'N/A')
    temp_f = current.get('temp_F', 'N/A')
    humidity = current.get('humidity', 'N/A')
    wind_kmph = current.get('windspeedKmph', 'N/A')
    description_list = current.get('weatherDesc', [])
    description = 'N/A'
    if description_list and isinstance(description_list, list):
        description = description_list[0].get('value', 'N/A')

    markdown = (
        f"# Weather for {city}\n\n"
        f"- Condition: {description}\n"
        f"- Temperature: {temp_c}°C / {temp_f}°F\n"
        f"- Humidity: {humidity}%\n"
        f"- Wind Speed: {wind_kmph} km/h\n"
    )

    return markdown


def run(inputs):
    city = inputs.get('city')
    units = inputs.get('units', 'metric')

    if not city or not isinstance(city, str):
        return {
            'success': False,
            'error': 'Input "city" is required and must be a string'
        }

    city_encoded = urllib.parse.quote(city)

    unit_flag = ''
    if units == 'imperial':
        unit_flag = '?u'

    url = f'https://wttr.in/{city_encoded}{unit_flag}&format=j1' if unit_flag else f'https://wttr.in/{city_encoded}?format=j1'

    request = urllib.request.Request(
        url,
        headers={
            'User-Agent': 'SkillFoundryWeatherSkill/1.0'
        }
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode('utf-8'))

        current_conditions = data.get('current_condition', [])
        if not current_conditions:
            return {
                'success': False,
                'error': 'No weather data available for the requested city'
            }

        current = current_conditions[0]
        markdown = _build_markdown(city, current)

        return {
            'success': True,
            'city': city,
            'markdown': markdown
        }

    except Exception as exc:
        return {
            'success': False,
            'error': f'Unable to fetch weather data: {str(exc)}'
        }
