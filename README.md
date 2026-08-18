# Docker Doctor

> Turn Docker errors and container failures into actionable diagnostics.

Docker Doctor analyzes errors, logs, and runtime conditions to identify probable causes faster through a CLI, REST API, and web interface.

## Business problem

Container incidents often begin with a terse exit code or hundreds of log lines. Troubleshooting requires correlating signals, resources, container state, daemon availability, disk capacity, and known patterns. Docker Doctor brings those checks into one workflow.

## What it delivers

- Exit-code and signal explanations
- Log analysis, fuzzy search, probable causes, and confidence scores
- Docker daemon, container-state, and filesystem checks
- Aggregated diagnostic reports
- CLI, REST API, and web interfaces

## Quick demo

Requires Python 3.12+.

```bash
git clone https://github.com/JVRLC/docker-doctor.git
cd docker-doctor
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python cli.py explain 137
python cli.py search oom
python cli.py analyze error.log
docker logs my-container 2>&1 | python cli.py analyze
python cli.py doctor
python cli.py report
```

## REST API and web demo

```bash
uvicorn app:app --reload
```

Open `http://localhost:8000/`, or call the API:

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"log":"container exited with code 137"}'
```

Endpoints include `/errors`, `/errors/{code}`, `/search`, `/analyze`, `/doctor`, and `/report`.

## Architecture

```text
Diagnostic knowledge base → Diagnostic engine → CLI / REST API / Web UI
```

The core separates knowledge indexing, fuzzy search, parsing, analysis, Docker inspection, and report generation from its interfaces.

## Testing

```bash
pytest -q
```

Log analysis and knowledge-base operations work without a running Docker daemon.

## Technologies

**Python · FastAPI · REST API · Docker SDK · Typer · Rich · RapidFuzz · pytest · JSON**

## Typical use cases

Internal DevOps tools, automated log analysis, diagnostic APIs, Docker monitoring, support tooling, and operational automation.

## About

This portfolio project demonstrates my approach to Python automation, backend APIs, Docker diagnostics, and internal developer tooling.
