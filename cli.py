"""kilns: a command-line tool over the pottery kiln log.

    python cli.py seed                       # load the sample kilns, firings, readings and service days
    python cli.py fire F-110 K2 2026-12-05 6 --peak 1222 --hours 9.5 --atmosphere oxidation
    python cli.py reading K2 1180.5          # log a thermocouple reading now
    python cli.py history K2                 # firings of one kiln (a @pxt.query)
    python cli.py summary                    # firings per kiln, mean and max peak
    python cli.py hot                        # readings over the kiln limit

Every command takes --dir (default `kilns`), which may also be a hosted path (`pxt://<your-org>:<your-db>/kilns`).
"""

import argparse
import csv
import datetime as dt
import json
from pathlib import Path

import pixeltable as pxt

import app

DATA = Path(__file__).parent / 'data'


def _rows(name):
    with open(DATA / name, newline='') as f:
        return list(csv.DictReader(f))


def cmd_seed(args):
    kilns = [{**r, 'max_cone': int(r['max_cone'])} for r in _rows('kilns.csv')]
    app.Kilns.insert(kilns, if_exists='ignore')
    firings = [
        {
            'firing_id': r['firing_id'], 'kiln_id': r['kiln_id'],
            'loaded_on': dt.date.fromisoformat(r['loaded_on']), 'target_cone': int(r['target_cone']),
            'peak_temp_c': float(r['peak_temp_c']) if r['peak_temp_c'] else None,
            'duration_h': float(r['duration_h']) if r['duration_h'] else None,
            'atmosphere': r['atmosphere'] or None, 'notes': r['notes'] or None,
        }
        for r in _rows('firings.csv')
    ]
    app.Firings.insert(firings, if_exists='ignore')
    readings = [
        {'logged_at': dt.datetime.fromisoformat(r['logged_at']), 'kiln_id': r['kiln_id'], 'temp_c': float(r['temp_c'])}
        for r in _rows('kiln_log.csv')
    ]
    app.KilnLog.insert(readings, if_exists='ignore')
    days = [
        {'service_day': dt.date.fromisoformat(r['service_day']), 'kiln_id': r['kiln_id'], 'task': r['task'],
         'done': r['done'] == 'true'}
        for r in _rows('maintenance.csv')
    ]
    app.Maintenance.insert(days, if_exists='ignore')
    print(json.dumps({t.__name__: t.count() for t in (app.Kilns, app.Firings, app.KilnLog, app.Maintenance)}))


def cmd_fire(args):
    status = app.Firings.insert([{
        'firing_id': args.firing_id, 'kiln_id': args.kiln_id, 'loaded_on': dt.date.fromisoformat(args.loaded_on),
        'target_cone': args.cone, 'peak_temp_c': args.peak, 'duration_h': args.hours,
        'atmosphere': args.atmosphere, 'notes': args.notes,
    }], if_exists='ignore')
    print(f'inserted {status.row_count_stats.inserted_rows} firing(s)')


def cmd_reading(args):
    at = dt.datetime.fromisoformat(args.at) if args.at else dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    app.KilnLog.insert([{'logged_at': at, 'kiln_id': args.kiln_id, 'temp_c': args.temp_c}], if_exists='ignore')
    row = app.KilnLog.where(app.KilnLog.logged_at == at).select(app.KilnLog.temp_f, app.KilnLog.over_limit).collect()
    print(row[0] if len(row) else 'not stored')


def cmd_history(args):
    for r in pxt.eval_udf(app.firings_for_kiln, kiln_id=args.kiln_id):
        print(r)


def cmd_summary(args):
    for r in app.firing_summary().collect():
        print(r)


def cmd_hot(args):
    rows = (
        app.KilnLog.where(app.KilnLog.over_limit)
        .order_by(app.KilnLog.logged_at)
        .select(app.KilnLog.logged_at, app.KilnLog.kiln_id, app.KilnLog.temp_c)
        .collect()
    )
    for r in rows:
        print(r)


def main():
    p = argparse.ArgumentParser(prog='kilns', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--dir', default='kilns', help='catalog directory, local or pxt://<your-org>:<your-db>/dir')
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('seed').set_defaults(fn=cmd_seed)
    f = sub.add_parser('fire')
    f.add_argument('firing_id'); f.add_argument('kiln_id'); f.add_argument('loaded_on'); f.add_argument('cone', type=int)
    f.add_argument('--peak', type=float); f.add_argument('--hours', type=float)
    f.add_argument('--atmosphere'); f.add_argument('--notes')
    f.set_defaults(fn=cmd_fire)
    r = sub.add_parser('reading'); r.add_argument('kiln_id'); r.add_argument('temp_c', type=float); r.add_argument('--at')
    r.set_defaults(fn=cmd_reading)
    h = sub.add_parser('history'); h.add_argument('kiln_id'); h.set_defaults(fn=cmd_history)
    sub.add_parser('summary').set_defaults(fn=cmd_summary)
    sub.add_parser('hot').set_defaults(fn=cmd_hot)
    args = p.parse_args()
    app.TableModel.bind_all(args.dir)
    args.fn(args)


if __name__ == '__main__':
    main()
