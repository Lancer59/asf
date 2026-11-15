"""
Temporary script to create a ServiceNow incident ticket.
Delete after use.
"""

import requests
import json
import base64

# ServiceNow instance details
INSTANCE_URL = "https://dev439559.service-now.com"
USERNAME = "admin"
PASSWORD = "2Gjz!o!EmOM4"

def create_incident():
    url = f"{INSTANCE_URL}/api/now/table/incident"

    credentials = base64.b64encode(f"{USERNAME}:{PASSWORD}".encode()).decode()
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Basic {credentials}"
    }

    # Ticket payload — adjust fields as needed
    payload = {
        "short_description": "Test incident created via API",
        "description": "This ticket was created programmatically using the ServiceNow REST API for testing purposes.",
        "category": "software",
        "urgency": "3",       # 1=High, 2=Medium, 3=Low
        "impact": "3",        # 1=High, 2=Medium, 3=Low
        "caller_id": "admin"
    }

    response = requests.post(
        url,
        headers=headers,
        data=json.dumps(payload)
    )

    if response.status_code == 201:
        result = response.json()["result"]
        print("✅ Ticket created successfully!")
        print(f"   Ticket Number : {result.get('number')}")
        print(f"   Sys ID        : {result.get('sys_id')}")
        print(f"   Short Desc    : {result.get('short_description')}")
        print(f"   State         : {result.get('state')}")
        print(f"   Link          : {INSTANCE_URL}/nav_to.do?uri=incident.do?sys_id={result.get('sys_id')}")
    else:
        print(f"❌ Failed to create ticket. Status: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    create_incident()
