---
name: servicenow-inc-status
description: Look up the status of an InC (incident) record in the specified ServiceNow
  instance using Basic Authentication.
---

## Purpose
Look up the status of an InC (incident) record in the specified ServiceNow instance using Basic Authentication.

## Agent instructions
Accept an InC identifier, query the ServiceNow incident table for an exact match by number, and return the matching record's number, state, and display status. Use the fixed instance https://dev491980.service-now.com and HTTP Basic Authentication credentials SNOW_UNAME and SNOW_PWORD injected via credentials.get_credential. Never expose credentials. Return a JSON object with success, number, state, status, and error keys. If no incident matches, return success=false and a clear not-found error. On HTTP, decoding, or network errors, return success=false and a concise error.

## Input contract
```json
{
  "number": {
    "type": "string",
    "required": true,
    "description": "Exact InC/incident number, such as INC0012345."
  }
}
```

## Output contract
A useful result that fulfills the purpose of servicenow_inc_status.

## Executable contract
The Python implementation must expose `run(inputs: dict)` and return the result. Helper functions are allowed, but `run` must call them as needed. Do not use `main()` or printed text as the skill result.
Runtime credentials are available through `from credentials import get_credential, CREDENTIALS` or directly as `get_credential(name)` and `CREDENTIALS`. Never hardcode credentials in source or ask users to put secrets in skill inputs.
