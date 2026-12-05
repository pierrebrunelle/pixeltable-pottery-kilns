<!-- pixeltable-example-app: 20261205-pottery-kilns -->
# pottery kilns CLI built with Pixeltable

![pottery kilns CLI built with Pixeltable](.github/social-preview.png)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-pottery-kilns?quickstart=1)
[![Built with Pixeltable](https://img.shields.io/badge/built%20with-Pixeltable-5b4bff)](https://pixeltable.com)
[![PyPI - pixeltable](https://img.shields.io/pypi/v/pixeltable?label=pixeltable)](https://pypi.org/project/pixeltable/)
[![GitHub stars](https://img.shields.io/github/stars/pixeltable/pixeltable?style=social)](https://github.com/pixeltable/pixeltable)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

A pottery studio logs its kilns, every firing (target cone, peak temperature, duration, atmosphere), thermocouple readings and kiln maintenance. Firings computes the cone band with a small UDF and the heating rate as an expression; KilnLog is keyed by the reading's timestamp and flags readings over the kiln limit; Maintenance is keyed by the service day. cli.py is an argparse tool over the tables (seed, fire, reading, history, summary, hot) that works the same against a local catalog or a hosted Pixeltable Cloud database. The README walks the schema forward the way a real project changes: add nullable columns, make a required column nullable, copy values into a renamed column, change a computed column's expression and recompute it, and drop the old column with --allow-destructive. The pxt CLI does the rest: pxt get with Date and Timestamp keys, pxt history, pxt mv into an archive directory and back, and pxt usage.

[Pixeltable](https://pixeltable.com) is open-source, Python-native **multimodal AI data infrastructure**: tables, incremental computed columns, UDFs, indexes and serving in one library, running locally or on Pixeltable Cloud.

> ⭐ **Like this example?** Star [pixeltable/pixeltable](https://github.com/pixeltable/pixeltable) on GitHub. It helps other developers find it.

## What this example shows

- **Incremental computed columns** powered by plain Python UDFs (`@pxt.udf`)
- **Importable UDF module**: UDFs live in `udfs.py`; tables and queries live in `app.py` (Pixeltable resolves UDFs by module path)
- **`pixeltable.toml`** declares a local database and a **Pixeltable Cloud** database, so the same code deploys with `pxt db update`



## What's inside

| File | What it is |
|------|------------|
| `.devcontainer/devcontainer.json` | GitHub Codespaces / Dev Container config: Python 3.12, installs `requirements.txt` |
| `.github/social-preview.png` | Social preview image (1280x640) |
| `CITATION.cff` | Citation metadata (authors, license, release date, keywords) |
| `SCHEMA_EVOLUTION.md` | Sample data |
| `app.py` | Tables declared as Python classes and `@pxt.query` functions |
| `cli.py` | kilns: a command-line tool over the pottery kiln log |
| `data/firings.csv` | Sample data |
| `data/kiln_log.csv` | Sample data |
| `data/kilns.csv` | Sample data |
| `data/maintenance.csv` | Sample data |
| `pixeltable.toml` | Project config: the local database plus a Pixeltable Cloud database (sizing, deploy excludes) |
| `udfs.py` | Pixeltable UDFs (`@pxt.udf`) in their own importable module, imported by `app.py` |
| `requirements.txt` / `pyproject.toml` | Dependencies (`pixeltable>=0.7.27`) |

**Tables**

| Table | Stored columns | Computed columns |
|-------|---------|------------------|
| `kilns` | `kiln_id`, `name`, `fuel`, `max_cone` | - |
| `firings` | `firing_id`, `kiln_id`, `loaded_on`, `target_cone`, `peak_temp_c`, `duration_h`, `atmosphere`, `notes` | `band` |
| `kiln_log` | `logged_at`, `kiln_id`, `temp_c` | - |
| `maintenance` | `service_day`, `kiln_id`, `task`, `done` | - |

## Run in your browser (GitHub Codespaces)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-pottery-kilns?quickstart=1)

1. Click **Open in GitHub Codespaces** above (or [this link](https://codespaces.new/pierrebrunelle/pixeltable-pottery-kilns?quickstart=1)). The dev container installs Python 3.12 and `pixeltable>=0.7.27` from `requirements.txt`.
2. In the codespace terminal, create the tables, seed them and run the app:

   ```bash
   pxt schema update app.py kilns
   python cli.py seed                      # load data/*.csv
   python cli.py fire F-110 K2 2026-12-05 6 --peak 1222 --hours 9.5 --atmosphere oxidation
   python cli.py reading K3 1310 --at 2026-12-05T09:15:00-08:00
   python cli.py summary                   # firings per kiln with mean and max peak
   pxt get kilns/maintenance 2026-11-21    # look up a row by its Date primary key
   pxt get kilns/kiln_log 2026-11-28T21:30:00-08:00 --cols kiln_id,temp_c,over_limit
   pxt history kilns/firings -n 5
   ```


## Quickstart

Requires Python 3.11+ and `pixeltable>=0.7.27`.

```bash
git clone https://github.com/pierrebrunelle/pixeltable-pottery-kilns.git
cd pixeltable-pottery-kilns
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Create the tables in a local catalog directory named `kilns`
pxt schema update app.py kilns

python cli.py seed                      # load data/*.csv
python cli.py fire F-110 K2 2026-12-05 6 --peak 1222 --hours 9.5 --atmosphere oxidation
python cli.py reading K3 1310 --at 2026-12-05T09:15:00-08:00
python cli.py summary                   # firings per kiln with mean and max peak
pxt get kilns/maintenance 2026-11-21    # look up a row by its Date primary key
pxt get kilns/kiln_log 2026-11-28T21:30:00-08:00 --cols kiln_id,temp_c,over_limit
pxt history kilns/firings -n 5
```

## Deploy to Pixeltable Cloud

The same `app.py` runs on [Pixeltable Cloud](https://pixeltable.com). Sign in (or get a free trial database with `pxt new`), point the second database entry in `pixeltable.toml` at your own database, then deploy:

```bash
pxt login                       # or: export PIXELTABLE_API_KEY=<your-api-key>
# edit pixeltable.toml: name = 'pxt://<your-org>:<your-db>'
pxt db update pxt://<your-org>:<your-db>                 # build the image and upload the project
pxt schema update app.py pxt://<your-org>:<your-db>       # create the tables at the database root (no per-app folder)
```

Keep keys in environment variables or `pxt secret set`, never in code.

## Code walkthrough

**1. Business logic is plain Python, in `udfs.py`.** A `@pxt.udf` function can be used as a column expression. Pixeltable records UDFs by module path (`udfs.cone_band`), so they live in their own importable module rather than inline in the app: the daemon, serving workers and Pixeltable Cloud import it again by that path.

```python
# udfs.py
@pxt.udf
def cone_band(target_cone: int) -> str:
    """Classify an Orton cone number as low-, mid- or high-fire."""
    if target_cone < 0:
        return 'low-fire'
    if target_cone <= MID_FIRE_MAX:
        return 'mid-fire'
    return 'high-fire'
```

**2. Tables are Python classes (`app.py`).** Annotated attributes are stored columns; attributes assigned an expression are **computed columns** (`band`), evaluated incrementally on every insert or update and recomputed when their inputs change.

```python
# app.py
class Firings(TableModel, name='firings'):
    firing_id = pxt.Column(type=pxt.String, primary_key=True)
    kiln_id: pxt.String
    loaded_on: pxt.Date
    target_cone: pxt.Int
    peak_temp_c: pxt.Float | None
    duration_h: pxt.Float | None
    atmosphere: pxt.String | None
    notes: pxt.String | None
    band = cone_band(target_cone)
    ramp_c_per_h = peak_temp_c / duration_h
```

**3. Queries are functions (`app.py`).** `@pxt.query` wraps a Pixeltable query so it can be called from Python or exposed as a route:

```python
# app.py
@pxt.query
def firings_for_kiln(kiln_id: str):
    return (
        Firings.where(Firings.kiln_id == kiln_id)
        .order_by(Firings.loaded_on)
        .select(Firings.firing_id, Firings.loaded_on, Firings.target_cone, Firings.band, Firings.ramp_c_per_h)
    )
```

## Learn more

- 🌐 Website: https://pixeltable.com
- 📚 Docs: https://docs.pixeltable.com
- 💻 Source: https://github.com/pixeltable/pixeltable (⭐ star it if Pixeltable is useful to you)
- 📦 PyPI: https://pypi.org/project/pixeltable/
- 🧩 More example apps: https://pierrebrunelle.github.io/awesome-pixeltable-apps/

**[More Pixeltable example apps →](https://pierrebrunelle.github.io/awesome-pixeltable-apps/)**

---

<sub>Built as part of a daily series of Pixeltable example apps · Pixeltable 0.7.27 · Python, incremental computed columns · Licensed under Apache-2.0.</sub>
