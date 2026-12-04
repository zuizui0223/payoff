"""Geometry-only holdout frame, disjoint from prior pilot cells and target blocks."""
import argparse,hashlib,io,json,zipfile
from pathlib import Path
import pandas as pd

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def run(root,out):
    gp=root/'payoff_macro01/land_grid.csv';pp=root/'payoff_macro01/geometry_pairs.csv'
    assert digest(gp)=='1406cd6925cef1dc5a6419fc450903026508ffeaf4fe937f877d264f0c406686'
    assert digest(pp)=='09134347d93edb7e4a23edf7a4861535843bf849b210f64291610704440a45b4'
    g=pd.read_csv(gp).set_index('cell_id');p=pd.read_csv(pp)
    with zipfile.ZipFile(root/'PAYOFF_macro03_20261202.zip') as z:
        raw=z.read('pilot_grid.csv');pilot=pd.read_csv(io.BytesIO(raw))
    q=p[(p.band_km==250)&p.complete_quartet];counts=q.groupby('target_id').size();assert len(counts)==3396 and counts.eq(4).all()
    targets=sorted(counts.index);expected=sorted(p[p.complete_quartet].groupby('target_id').size().loc[lambda x:x==12].index)
    import numpy as np
    chosen=[expected[i] for i in np.linspace(0,len(expected)-1,12,dtype=int)]
    prior=set(chosen)|set(p[p.target_id.isin(chosen)&p.complete_quartet].source_id)
    assert len(pilot)==156 and set(pilot.cell_id)==prior and set(pilot[pilot.pilot_target].cell_id)==set(chosen)
    prior_blocks={tuple(g.loc[t,['block_x','block_y']]) for t in chosen}
    candidates=[]
    for t,v in q.groupby('target_id'):
        if tuple(g.loc[t,['block_x','block_y']]) in prior_blocks or ({t}|set(v.source_id))&prior:continue
        h=hashlib.sha256(('PAYOFF-MACRO10-VALIDATION-V1|'+t).encode()).hexdigest()
        candidates.append(dict(target_id=t,block_x=int(g.loc[t,'block_x']),block_y=int(g.loc[t,'block_y']),rank_hash=h))
    c=pd.DataFrame(candidates);s=c.sort_values(['rank_hash','target_id']).drop_duplicates(['block_x','block_y']).sort_values(['block_x','block_y']);assert s.target_id.is_unique
    v=q[q.target_id.isin(s.target_id)].sort_values(['target_id','direction']);assert len(v)==4*len(s)
    ids=set(s.target_id)|set(v.source_id);assert not ids&prior
    out.mkdir(parents=True,exist_ok=True)
    s.to_csv(out/'validation_targets.csv',index=False);v.to_csv(out/'validation_pairs.csv',index=False);g.loc[sorted(ids)].reset_index().to_csv(out/'validation_cells.csv',index=False)
    r=dict(status='GEOMETRY_ONLY_NO_NEW_ENVIRONMENTAL_OUTCOMES',original_complete_250_targets=3396,prior_pilot_cells=len(prior),prior_target_blocks=len(prior_blocks),remaining_candidates=len(c),sample_targets=len(s),sample_blocks=len(s),links=len(v),distinct_cells=len(ids),prior_overlap_cells=len(ids&prior),rank_salt='PAYOFF-MACRO10-VALIDATION-V1',pilot_grid_sha256=hashlib.sha256(raw).hexdigest(),files={name:digest(out/name) for name in ['validation_targets.csv','validation_pairs.csv','validation_cells.csv']},notes='Fixed one target per remaining 1000-km projected block with eligible geometry, no outcome-based selection. Exclude prior pilot target blocks and any quartet sharing a prior pilot cell. Not probability sample or statistical independence; further source and QA gates retain all sampled targets.')
    (out/'validation_geometry_receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--root',type=Path,default=Path('/mnt/data'));a.add_argument('--out',type=Path,default=Path('/mnt/data/payoff_macro10'));p=a.parse_args();run(p.root,p.out)
