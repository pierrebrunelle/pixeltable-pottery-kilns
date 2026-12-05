# Evolving the kiln log schema

`app.py` is the current schema. It got there in three steps from a first version, the way a real project changes
after it has data. Each step is an edit to the models followed by `pxt schema diff` (the plan) and
`pxt schema update` (the change).

## v1: the first schema

`Firings` had a required `notes` column and an `hours` column:

```python
class Firings(TableModel, name='firings'):
    firing_id = pxt.Column(type=pxt.String, primary_key=True)
    kiln_id: pxt.String
    loaded_on: pxt.Date
    target_cone: pxt.Int
    peak_temp_c: pxt.Float | None
    hours: pxt.Float | None
    notes: pxt.String
    band = cone_band(target_cone)
    ramp_c_per_h = peak_temp_c / hours
```

## Step 1: additive changes

Add `duration_h` and `atmosphere` (new input columns on a table with rows must be nullable) and make `notes`
optional:

```text
$ pxt schema diff app.py kilns
~ kilns/firings            update
    ~ column 'notes' will become nullable  safe
    + column 'atmosphere' will be added  safe
    + column 'duration_h' will be added  safe
Plan: 0 create, 1 update, 3 unchanged, 0 extra  |  0 destructive
$ pxt schema update app.py kilns
```

Copy the old values into the new column:

```python
Firings.update({'duration_h': Firings.hours})
```

## Step 2: a new expression, a dropped column, a new computed column

Point `ramp_c_per_h` at `duration_h`, remove `hours`, and add `KilnLog.over_limit`:

```text
$ pxt schema diff app.py kilns
~ kilns/firings            update
    ~ the value expression of computed column 'ramp_c_per_h' will be updated; existing values will not be recomputed  safe
    - column 'hours' will be dropped  DESTRUCTIVE
~ kilns/kiln_log           update
    + column 'over_limit' will be added  safe
Plan: 0 create, 2 update, 2 unchanged, 0 extra  |  1 destructive
$ pxt schema update app.py kilns                        # refused: exit 3, nothing applied
$ pxt schema update app.py kilns --allow-destructive -f
$ pxt recompute kilns/firings ramp_c_per_h -f           # existing rows keep old values until recomputed
```

`pxt history kilns/firings` shows each step as its own version:

```text
version  change_type  updates  schema_change
6        data         7
5        schema       0        Altered: ramp_c_per_h (value expression changed), Dropped: hours
2        schema       7        Added: duration_h, atmosphere, Altered: notes (type changed to String | None)
```

## Moving a table

`pxt mv` moves a table to another directory; the directory must exist first:

```bash
python -c "import pixeltable as pxt; pxt.create_dir('kilns/archive', if_exists='ignore')"
pxt mv kilns/maintenance kilns/archive
pxt schema diff app.py kilns     # now plans to create kilns/maintenance and lists kilns/archive/maintenance as extra
pxt mv kilns/archive/maintenance kilns
```

The same commands work against a hosted database: use `pxt://<your-org>:<your-db>/kilns` as the directory.
