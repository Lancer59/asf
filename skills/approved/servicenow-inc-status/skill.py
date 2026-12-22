import json
import urllib.error
import urllib.parse
import urllib.request
from credentials import get_credential

BASE_URL = "https://dev491980.service-now.com"


def run(inputs):
    number = inputs.get("number")
    if not isinstance(number, str) or not number.strip():
        return {"success": False, "number": number, "state": None, "status": None, "error": "number must be a non-empty string"}

    username = get_credential("SNOW_UNAME")
    password = get_credential("SNOW_PWORD")
    if not username or not password:
        return {"success": False, "number": number, "state": None, "status": None, "error": "ServiceNow credentials are not configured"}

    query = urllib.parse.urlencode({
        "sysparm_query": "number=" + number.strip(),
        "sysparm_fields": "number,state",
        "sysparm_display_value": "all",
        "sysparm_limit": "1",
    })
    url = BASE_URL + "/api/now/table/incident?" + query
    token = (username + ":" + password).encode("utf-8")
    request = urllib.request.Request(url, headers={
        "Authorization": "Basic " + __import__("base64").b64encode(token).decode("ascii"),
        "Accept": "application/json",
    })

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
        records = payload.get("result", [])
        if not records:
            return {"success": False, "number": number.strip(), "state": None, "status": None, "error": "No matching InC record found"}
        record = records[0]
        state_value = record.get("state")
        if isinstance(state_value, dict):
            state = state_value.get("value")
            status = state_value.get("display_value")
        else:
            state = state_value
            status = state_value
        return {"success": True, "number": record.get("number", number.strip()), "state": state, "status": status, "error": None}
    except urllib.error.HTTPError as exc:
        return {"success": False, "number": number.strip(), "state": None, "status": None, "error": "ServiceNow returned HTTP " + str(exc.code)}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError, OSError) as exc:
        return {"success": False, "number": number.strip(), "state": None, "status": None, "error": "ServiceNow request failed: " + str(exc)}
