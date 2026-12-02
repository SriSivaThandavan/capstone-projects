# NetPulse

A learning exercise: a layered FastAPI device-monitoring API. It does not ping
devices and stores data only in memory. Restarting the process clears all data;
run a single server process because separate workers do not share memory.

## Run

From this directory, create and select a Python virtual environment (Python 3.9+):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for Swagger or
http://127.0.0.1:8000/openapi.json for the generated API contract. FastAPI
generates the OpenAPI schema from route definitions and Pydantic models.

## Try the alert

In Swagger, use `POST /devices` with:

```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

Use `PATCH /devices/RTR-101/status` twice with `{"status": "offline"}`.
`GET /alerts` should show exactly one alert. Registering the same ID again
returns 409; an unknown device returns 404. Restart the server for a clean run.

## Tests

```sh
python -m pytest -q
```

## Architecture

Routes handle HTTP and translate errors; the service applies business rules;
the repository encapsulates storage; the event function creates offline alerts.
They form a modular monolith: one application and one deployment. A future
database repository can implement the same repository interface and be injected
into the service without changing its business rules.
