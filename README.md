# Docker Doctor

> Diagnose Docker like a pro.

Docker Doctor analyzes Docker errors and helps you find the probable cause fast.
It ships as a CLI, a REST API, and a small web interface, all backed by the same
JSON knowledge base.

## Install

```bash
cd docker-doctor
pip install -e ".[dev]"
```

Requires Python 3.12+. The Docker SDK is optional at runtime: `explain`, `search`,
and `analyze` work without a running daemon; `doctor`, `inspect`, and `report`
degrade gracefully when Docker is unreachable.

## CLI

```bash
docker-doctor explain 137            # explain an exit code or signal
docker-doctor search oom             # search the knowledge base
docker-doctor analyze error.log      # analyze a log file
docker-doctor analyze                # analyze a log pasted on stdin
docker-doctor doctor                 # check the local Docker environment
docker-doctor inspect <container>    # diagnose a container's state
docker-doctor report                 # full report with recommendations
docker-doctor version
```

During development, run the CLI directly with `python cli.py <command>`.

## API

```bash
uvicorn app:app --reload
```

| Method | Route            | Purpose                          |
|--------|------------------|----------------------------------|
| GET    | `/errors`        | list entries (optional `?category=`) |
| GET    | `/errors/{code}` | one entry by code or signal      |
| GET    | `/search?q=`     | fuzzy search                     |
| POST   | `/analyze`       | analyze a log (`{"log": "..."}`) |
| GET    | `/doctor`        | environment checks               |
| GET    | `/report`        | report with recommendations      |
| GET    | `/`              | web interface                    |

## Web

Start the API, then open `http://localhost:8000/`. The page offers instant
search and log analysis with a confidence readout per diagnosis.

## Knowledge base

Each error lives in a JSON file under `data/`, grouped by domain (exit codes,
signals, build, registry, filesystem, containerd, compose). Adding a new error
is a matter of appending one object; the `patterns` field drives automatic log
detection. This is the intended extension point for new errors and environments.

## Tests

```bash
pytest -q
```

## Layout

```
docker-doctor/
  app.py            REST API (FastAPI)
  cli.py            command line interface (Typer + Rich)
  doctor/           core engine
    database.py     load and index the knowledge base
    search.py       fuzzy search (RapidFuzz)
    analyzer.py     log analysis with confidence
    parser.py       log normalization helpers
    docker.py       Docker SDK wrapper
    inspector.py    container state diagnosis
    daemon.py       daemon and version checks
    filesystem.py   disk space checks
    report.py       aggregated report
    utils.py        shared types
  data/             JSON knowledge base
  web/              single-file web interface
  tests/            pytest suite
```