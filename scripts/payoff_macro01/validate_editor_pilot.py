"""Validate the three Macro03 Code Editor pilot CSVs against pinned geography.
No Earth Engine credentials needed for local validation. No prediction or effect fit.
"""
import argparse
import json
import re
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from export_ee import (GRID_SHA, PAIR_SHA, PH, LC, CL, PH_FIELDS,
                       climate_fields, days, selected_grid, sha)
from validate_exports import normalize

SCHEMA = 'PAYOFF_MACRO03_EDITOR_V1'
YEAR = 2017
COMMON = ['cell_id', 'run_id', 'year', 'schema']


def need(ok, message):
    if not ok:
        raise ValueError('HOLD: ' + message)


def manifest_check(exports, ids, targets):
    paths = sorted(exports.glob('payoff_macro03_pilot_*_manifest_2017*.csv'))
    need(len(paths) == 1, 'one manifest from one editor run required')
    m = pd.read_csv(paths[0], dtype=str, keep_default_na=False)
    need(len(m) == 1, 'manifest must have one row')
    m = m.iloc[0].to_dict()
    expected = dict(schema=SCHEMA, year=str(YEAR), grid_sha256=GRID_SHA,
                    pairs_sha256=PAIR_SHA, cell_ids='|'.join(ids),
                    target_ids='|'.join(targets), phenology_collection=PH,
                    landcover_collection=LC, climate_collection=CL,
                    crs='EPSG:6933', phenology_scale_m='500', climate_scale_m='10000',
                    climate_dates='|'.join(map(str, days(YEAR))))
    for k, v in expected.items():
        need(m.get(k) == v, 'manifest field ' + k)
    run = m.get('run_id', '')
    need(re.fullmatch(r'r[0-9]{17}', run) is not None, 'run id')
    prefix = 'payoff_macro03_pilot_' + run + '_'
    need(paths[0].name.startswith(prefix + 'manifest_2017'), 'manifest filename')
    for k in ('phenology_image_index', 'landcover_image_index', 'climate_notice'):
        need(bool(m.get(k)), 'missing ' + k)
    ix = m.get('climate_indices', '').split('|')
    need(len(ix) == len(days(YEAR)) and len(set(ix)) == len(ix) and all(ix), 'daily image index census')
    return m, prefix, paths[0]


def read_table(exports, prefix, kind, fields, ids, run):
    files = sorted(exports.glob(prefix + kind + '_2017*.csv'))
    need(bool(files), 'missing ' + kind + ' export')
    d = pd.concat([pd.read_csv(f, dtype={'cell_id':str, 'run_id':str, 'schema':str})
                   for f in files], ignore_index=True)
    need(set(COMMON + fields) <= set(d.columns), kind + ' fields')
    need(d.cell_id.is_unique and set(d.cell_id) == set(ids), kind + ' exact cell support')
    need(d.run_id.eq(run).all() and d.schema.eq(SCHEMA).all()
         and pd.to_numeric(d.year, errors='raise').eq(YEAR).all(), kind + ' mixed run/year/schema')
    d = d.set_index('cell_id').loc[ids, fields].apply(pd.to_numeric, errors='raise')
    return d, {f.name:sha(f) for f in files}


def validate(root, exports, out):
    need(not out.exists(), 'new output directory required')
    g, targets = selected_grid(root, False)
    ids = sorted(g.cell_id.tolist())
    need(len(ids) == 156 and len(targets) == 12, 'pinned pilot support')
    m, prefix, mf = manifest_check(exports, ids, targets)
    ph, a = read_table(exports, prefix, 'phenology', PH_FIELDS, ids, m['run_id'])
    cl, b = read_table(exports, prefix, 'temperature', climate_fields(YEAR), ids, m['run_id'])
    target, weather = normalize(ph, cl, YEAR)
    need(len(target) == 156 and len(weather) == 156*len(days(YEAR)), 'normalized support')
    receipt = dict(status='PILOT_COVERAGE_VALIDATED_NOT_FORECASTED',
                   mode='pilot', year=YEAR, run_id=m['run_id'],
                   source_manifest_sha256=sha(mf), geometry_sha256=[GRID_SHA, PAIR_SHA],
                   export_sha256={**a, **b}, source_metadata=m,
                   cells=len(target), target_eligible=int(target.target_eligible.sum()),
                   target_ineligible=int((~target.target_eligible).sum()),
                   climate_rows=len(weather), climate_valid=int(weather.temperature_c.notna().sum()),
                   notes='Manifest and CSV consistency only; not independent provider authentication. No full-series coverage or forecast result.')
    out.mkdir(parents=True, exist_ok=False)
    target.to_csv(out/'target_2017.csv', index=False)
    weather.to_csv(out/'temperature_2017.csv.gz', index=False, compression={'method':'gzip','mtime':0})
    (out/'pilot_coverage_receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    return receipt


def self_test(root):
    # Artificial numeric values; exact real pilot geometry only. Not ecological evidence.
    g, targets = selected_grid(root, False); ids = sorted(g.cell_id.tolist())
    run = 'r20261202000000000'; prefix = 'payoff_macro03_pilot_' + run + '_'
    with tempfile.TemporaryDirectory() as td:
        base = Path(td); ex = base/'exports'; ex.mkdir()
        manifest = dict(schema=SCHEMA,run_id=run,year=YEAR,grid_sha256=GRID_SHA,pairs_sha256=PAIR_SHA,
                        cell_ids='|'.join(ids),target_ids='|'.join(targets),phenology_collection=PH,
                        landcover_collection=LC,climate_collection=CL,landcover_image_index='fixture_lc',
                        phenology_image_index='fixture_ph',climate_dates='|'.join(map(str,days(YEAR))),
                        climate_indices='|'.join('fixture_'+str(d) for d in days(YEAR)),crs='EPSG:6933',
                        phenology_scale_m=500,climate_scale_m=10000,climate_notice='FIXTURE ONLY')
        mf=ex/(prefix+'manifest_2017.csv');pd.DataFrame([manifest]).to_csv(mf,index=False)
        common=dict(cell_id=ids,run_id=run,year=YEAR,schema=SCHEMA)
        ph=pd.DataFrame({**common,**dict(zip(PH_FIELDS,[1e10,8e9,4e9,4e11,3e9]))})
        ph.loc[0,'valid_area_m2']=0;ph.loc[0,'greenup_day_area']=0;ph.loc[0,'best_area_m2']=0
        cl=pd.DataFrame({**common,**{k:(8.0 if k.startswith('T_') else 1.0) for k in climate_fields(YEAR)}})
        cl.loc[0,'V_20170101']=0.25
        pf=ex/(prefix+'phenology_2017.csv');tf=ex/(prefix+'temperature_2017.csv')
        ph.to_csv(pf,index=False);cl.to_csv(tf,index=False)
        r=validate(root,ex,base/'pass'); assert r['cells']==156 and r['target_eligible']==155
        assert r['climate_rows']==28236 and r['climate_valid']==28235
        n=0
        def reject(name):
            nonlocal n
            try: validate(root,ex,base/name)
            except (ValueError,AssertionError): n+=1
            else: raise AssertionError('did not reject '+name)
        pd.DataFrame([{**manifest,'climate_collection':'wrong'}]).to_csv(mf,index=False);reject('wrong_product')
        pd.DataFrame([{**manifest,'climate_dates':'wrong'}]).to_csv(mf,index=False);reject('wrong_dates')
        pd.DataFrame([manifest]).to_csv(mf,index=False)
        x=ph.copy();x.loc[0,'run_id']='different';x.to_csv(pf,index=False);reject('mixed_run')
        pd.concat([ph,ph.iloc[[0]]]).to_csv(pf,index=False);reject('duplicate_cell')
        ph.iloc[:-1].to_csv(pf,index=False);reject('missing_cell')
        ph.to_csv(pf,index=False)
        cl.drop(columns=['T_20170101']).to_csv(tf,index=False);reject('missing_daily_field')
        x=cl.copy();x.loc[1,'T_20170101']=np.nan;x.to_csv(tf,index=False);reject('missing_temperature_with_support')
        tf.unlink();reject('missing_export')
        assert n==8
    return dict(status='SOFTWARE_FIXTURE_ONLY',positive_tests=1,rejection_tests=n,environmental_rows_read=0)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True)
    ap.add_argument('--exports',type=Path);ap.add_argument('--out',type=Path);ap.add_argument('--self-test',action='store_true')
    a=ap.parse_args()
    if a.self_test: print(json.dumps(self_test(a.root),indent=2));return
    need(a.exports is not None and a.out is not None, 'exports and out required')
    print(json.dumps(validate(a.root,a.exports,a.out),indent=2))


if __name__=='__main__': main()
