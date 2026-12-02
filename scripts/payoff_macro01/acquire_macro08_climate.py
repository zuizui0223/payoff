"""Use validated Macro07 public file transport with new fixed 60-cell design."""
import argparse,importlib.metadata,json
from pathlib import Path
import pandas as pd
import acquire_macro07_area as a
from acquire_macro08_targets import idcheck
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);x=p.parse_args()
    a.DESIGN=Path('data/payoff_macro08_fixed_quartets_20261202.json')
    d=json.loads(a.DESIGN.read_text());idcheck(d);pts=a.points()
    assert len(pts)==6060
    x.out.mkdir(exist_ok=False);pd.DataFrame(pts).to_csv(x.out/'sample_points.csv',index=False)
    (x.out/'environment.json').write_text(json.dumps({k:importlib.metadata.version(k) for k in ('omfiles','numpy','pandas','pyproj','requests')},indent=2))
    a.read_year(2017,pts,x.out)
if __name__=='__main__':main()
