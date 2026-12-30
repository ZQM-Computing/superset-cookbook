# Installation and runtime prerequisites

## Current offline pattern

The chart-definition fixture uses bundled data and standard-library processing. It does not require Superset, Docker, Postgres, DuckDB, a browser, credentials, or network access.

```bash
python examples/pattern.py
python -m unittest discover -s tests -v
```

## Optional Apache Superset service

Live dashboard/SQL exploration requires a Superset deployment and a supported metadata database/cache configuration. This repository does not pin a Superset release or provide a verified Compose deployment.

Use the official [Apache Superset installation documentation](https://superset.apache.org/docs/installation/installing-superset-using-docker-compose/). Choose one release and use its matching Compose/configuration instructions. Review metadata database persistence, SECRET_KEY, admin bootstrap, database credentials, exposed ports, and upgrade procedures. Keep the UI private and use a disposable datasource with synthetic data.

**Status: offline fixture runnable; live Superset deployment and datasource integration not implemented or validated.**
