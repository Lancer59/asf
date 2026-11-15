import json
import urllib.request
import urllib.error
from credentials import get_credential

INSTANCE_URL = "https://dev439559.service-now.com"
API_PATH = "/api/now/table/incident"


def run(inputs):
    short_description = inputs.get("short_description")
    priority = inputs.get("priority")

    if not short_description:
        return {
            "success": False,
            "status_code": 400,
            "error": "Missing required input: short_description"
        }

    if priority is None:
        return {
            "success": False,
            "status_code": 400,
            "error": "Missing required input: priority"
        }

    try:
        username = get_credential("SNOW_UNAME")
        password = get_credential("SNOW_PWORD")
    except Exception as exc:
        return {
            "success": False,
            "status_code": 500,
            "error": f"Failed to load credentials: {str(exc)}"
        }

    payload = {
        "short_description": short_description,
        "priority": str(priority)
    }

    data = json.dumps(payload).encode("utf-8")

    password_manager = urllib.request.HTTPPasswordMgrWithDefaultRealm()
    password_manager.add_password(None, INSTANCE_URL, username, password)
    handler = urllib.request.HTTPBasicAuthHandler(password_manager)
    opener = urllib.request.build_opener(handler)

    request = urllib.request.Request(
        INSTANCE_URL + API_PATH,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json"
        },
        method="POST"
    )

    try:
        response = opener.open(request)
        response_body = response.read().decode("utf-8")
        parsed = json.loads(response_body)
        result = parsed.get("result", {})

        return {
            "success": True,
            "status_code": response.getcode(),
            "incident": {
                "sys_id": result.get("sys_id"),
                "number": result.get("number"),
                "short_description": result.get("short_description"),
                "priority": result.get("priority")
            }
        }
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        return {
            "success": False,
            "status_code": exc.code,
            "error": error_body
        }
    except Exception as exc:
        return {
            "success": False,
            "status_code": 500,
            "error": str(exc)
        }
