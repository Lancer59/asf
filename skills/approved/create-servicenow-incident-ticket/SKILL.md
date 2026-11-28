---
name: create-servicenow-incident-ticket
description: Create a ServiceNow incident ticket in the specified ServiceNow instance
  using basic authentication and user-provided incident details.
---

## Purpose
Create a ServiceNow incident ticket in the specified ServiceNow instance using basic authentication and user-provided incident details.

## Agent instructions
This skill creates a ServiceNow incident ticket using the ServiceNow Table API.

Inputs:
- short_description (string, required): The incident short description.
- priority (integer, required): Incident priority value accepted by the ServiceNow instance.

Behavior:
1. Read the ServiceNow username from the SNOW_UNAME credential and password from the SNOW_PWORD credential.
2. Send an authenticated POST request to https://dev439559.service-now.com/api/now/table/incident.
3. Include the provided short_description and priority in the JSON request body.
4. Return a JSON object containing success status, HTTP status code, and selected incident fields when successful.
5. Return an error object when the API request fails or credentials are unavailable.

Output:
- success (boolean): Whether the incident was created successfully.
- status_code (integer): HTTP response status code.
- incident (object, optional): Created incident details including sys_id and number.
- error (string, optional): Error message when the request fails.

## Input contract
```json
{
  "short_description": {
    "type": "string",
    "required": true
  },
  "priority": {
    "type": "integer",
    "required": true
  }
}
```

## Output contract
A useful result that fulfills the purpose of create_servicenow_incident_ticket.

## Executable contract
The Python implementation must expose `run(inputs: dict)` and return the result. Helper functions are allowed, but `run` must call them as needed. Do not use `main()` or printed text as the skill result.
Runtime credentials are available through `from credentials import get_credential, CREDENTIALS` or directly as `get_credential(name)` and `CREDENTIALS`. Never hardcode credentials in source or ask users to put secrets in skill inputs.
