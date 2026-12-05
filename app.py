"""Pottery kiln firing log built with Pixeltable.

`Kilns` lists the studio's kilns, `Firings` records each firing (target cone, peak temperature, duration, atmosphere)
with computed columns for the cone band and the heating rate, `KilnLog` stores thermocouple readings keyed by
timestamp, and `Maintenance` keeps one service entry per day. `cli.py` is a small command-line tool over these
tables; the `pxt` CLI inspects them (`pxt get`, `pxt rows`, `pxt history`, `pxt mv`).
"""

import pixeltable as pxt
import pixeltable.functions as pxtf
from udfs import cone_band

TableModel = pxt.model_base()

KILN_LIMIT_C = 1300.0


class Kilns(TableModel, name='kilns'):
    kiln_id = pxt.Column(type=pxt.String, primary_key=True)
    name: pxt.String
    fuel: pxt.String
    max_cone: pxt.Int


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


class KilnLog(TableModel, name='kiln_log'):
    logged_at = pxt.Column(type=pxt.Timestamp, primary_key=True)
    kiln_id: pxt.String
    temp_c: pxt.Float
    temp_f = temp_c * 1.8 + 32.0
    over_limit = temp_c > KILN_LIMIT_C


class Maintenance(TableModel, name='maintenance'):
    service_day = pxt.Column(type=pxt.Date, primary_key=True)
    kiln_id: pxt.String
    task: pxt.String
    done: pxt.Bool


@pxt.query
def firings_for_kiln(kiln_id: str):
    return (
        Firings.where(Firings.kiln_id == kiln_id)
        .order_by(Firings.loaded_on)
        .select(Firings.firing_id, Firings.loaded_on, Firings.target_cone, Firings.band, Firings.ramp_c_per_h)
    )


def firing_summary():
    """Firings per kiln with the mean peak temperature and the hottest firing."""
    return Firings.group_by(Firings.kiln_id).select(
        Firings.kiln_id,
        firings=pxtf.count(Firings.firing_id),
        mean_peak_c=pxtf.mean(Firings.peak_temp_c),
        max_peak_c=pxtf.max(Firings.peak_temp_c),
    )
