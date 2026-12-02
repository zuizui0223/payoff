"""Extend validated public bulk footprint to 2001–24, excluding previously verified 2017."""
import argparse,importlib.metadata,json
from pathlib import Path
import pandas as pd
from acquire_macro07_area import points,read_year
GROUPS={'a':[2001,2002,2003,2004,2005,2006],'b':[2007,2008,2009,2010,2011,2012],'c':[2013,2014,2015,2016,2018,2019],'d':[2020,2021,2022,2023,2024]}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--group',choices=GROUPS,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    a.out.mkdir(exist_ok=False)
    pts=points();pd.DataFrame(pts).to_csv(a.out/'sample_points.csv',index=False)
    (a.out/'environment.json').write_text(json.dumps({k:importlib.metadata.version(k) for k in ('omfiles','numpy','pandas','pyproj','requests')},indent=2))
    # All years fixed before results. Stop on any source failure, never retry refusal.
    for y in GROUPS[a.group]:
        read_year(y,pts,a.out)
    (a.out/'group_receipt.json').write_text(json.dumps({'status':'SOURCE_EXTRACTED_NOT_SCORED','group':a.group,'years':GROUPS[a.group]},indent=2))
if __name__=='__main__':main()
