"""PAYOFF-B macro pilot geometry; no phenological or meteorological outcomes read."""
import argparse
import hashlib
import json
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
import shapely
from pyproj import Geod, Transformer
from scipy.spatial import cKDTree

STEP=100_000
CRS='EPSG:6933'
MINLAT,MAXLAT=30,70
LAND_MIN=.5
BANDS=(250,500,1000)
TOL=.15
DIRECTIONS={'N':0.,'E':90.,'S':180.,'W':270.}
SECTOR=45.
GEOD=Geod(ellps='WGS84')
EXPECTED_SHP='08e341606e8391e458c3f08deb312de664b56bfae376064c5aa0aee6681a5f55'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build(landfile,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    landfile=Path(landfile)
    assert sha(landfile)==EXPECTED_SHP, 'HOLD: shoreline fixture differs; audit version before new frame'
    parts={p.name:sha(p) for p in sorted(landfile.parent.glob(landfile.stem+'.*'))}
    land=gpd.read_file(landfile)
    assert land.crs.to_epsg()==4326 and len(land)==177 and land.is_valid.all()
    # Dissolve in geographic coordinates first; clip away polar geometry before projection.
    geographic=shapely.intersection(shapely.union_all(land.geometry.to_numpy()),shapely.box(-180,25,180,75))
    geographic=shapely.segmentize(geographic,.1)
    union=gpd.GeoSeries([geographic],crs=4326).to_crs(CRS).iloc[0];assert union.is_valid
    fw=Transformer.from_crs(4326,CRS,always_xy=True);inv=Transformer.from_crs(CRS,4326,always_xy=True)
    xmax=fw.transform(180,0)[0];ymin=fw.transform(0,MINLAT)[1];ymax=fw.transform(0,MAXLAT)[1]
    xs=np.arange(int(np.ceil(-xmax/STEP)),int(np.floor(xmax/STEP)))
    ys=np.arange(int(np.ceil(ymin/STEP-.5)),int(np.floor(ymax/STEP-.5))+1)
    ix,iy=np.meshgrid(xs,ys,indexing='xy');ix,iy=ix.ravel(),iy.ravel()
    x=(ix+.5)*STEP;y=(iy+.5)*STEP
    lon,lat=inv.transform(x,y);assert np.all((lat>=MINLAT)&(lat<=MAXLAT))
    cells=shapely.box(ix*STEP,iy*STEP,(ix+1)*STEP,(iy+1)*STEP)
    pts=shapely.points(x,y)
    shapely.prepare(union)
    intersects=shapely.intersects(union,cells)
    frac=np.zeros(len(ix));frac[intersects]=shapely.area(shapely.intersection(cells[intersects],union))/STEP**2
    assert np.all((frac>=-1e-9)&(frac<=1+1e-9));frac=np.clip(frac,0,1)
    center=shapely.covers(union,pts);eligible=center&(frac>=LAND_MIN)
    grid=pd.DataFrame(dict(cell_id=[f'x{i:+04d}_y{j:+04d}' for i,j in zip(ix,iy)],ix=ix,iy=iy,x_m=x.astype(int),y_m=y.astype(int),lon=lon,lat=lat,land_fraction=frac,center_on_land=center,geometry_eligible=eligible,block_x=ix//10,block_y=iy//10))
    grid=grid.sort_values('cell_id').reset_index(drop=True);assert grid.cell_id.is_unique
    g=grid[grid.geometry_eligible].copy().reset_index(drop=True)
    # The search prefilter is deliberately conservative (Earth curvature radius >6330 km).
    lon=g.lon.to_numpy();lat=g.lat.to_numpy();ids=g.cell_id.to_numpy();rr=np.radians(lon);pp=np.radians(lat)
    v=np.column_stack([np.cos(pp)*np.cos(rr),np.cos(pp)*np.sin(rr),np.sin(pp)])
    tree=cKDTree(v);neighbors=tree.query_ball_point(v,2*np.sin((max(BANDS)*(1+TOL)/6330)/2))
    rows=[]
    for i,nb in enumerate(neighbors):
        j=np.array([k for k in nb if k!=i],dtype=int)
        az,_,distance=GEOD.inv(np.full(len(j),lon[i]),np.full(len(j),lat[i]),lon[j],lat[j]);az=az%360;distance=distance/1000
        for band in BANDS:
            candidates=(distance>=band*(1-TOL))&(distance<=band*(1+TOL));group=[]
            for name,degree in DIRECTIONS.items():
                # Half-open sectors partition all bearings. Direction is from target toward source.
                rel=(az-degree+180)%360-180
                possible=np.flatnonzero(candidates&(rel>=-SECTOR)&(rel<SECTOR))
                k=min(possible,key=lambda k:(abs(distance[k]-band),abs(rel[k]),ids[j[k]])) if len(possible) else None
                group.append(dict(target_id=ids[i],band_km=band,direction=name,source_id=ids[j[k]] if k is not None else '',distance_km=float(distance[k]) if k is not None else np.nan,bearing_deg=float(az[k]) if k is not None else np.nan,n_candidates=len(possible)))
            full=all(x['source_id']!='' for x in group)
            for x in group:x['complete_quartet']=full
            rows.extend(group)
    pairs=pd.DataFrame(rows);assert len(pairs)==len(g)*len(BANDS)*len(DIRECTIONS)
    good=pairs[pairs.source_id!=''];assert (good.target_id!=good.source_id).all() and set(good.source_id)<=set(ids)
    assert np.all(abs(good.distance_km-good.band_km)<=good.band_km*TOL+1e-9)
    assert not good.duplicated(['target_id','band_km','source_id']).any()
    full=good[good.complete_quartet];assert full.groupby(['target_id','band_km']).size().eq(4).all()
    # Independent all-grid geodesic search of 20 evenly spaced target indices.
    checks=0
    for i in np.linspace(0,len(g)-1,20,dtype=int):
        az,_,dist=GEOD.inv(np.full(len(g),lon[i]),np.full(len(g),lat[i]),lon,lat);az=az%360;dist/=1000
        for b in BANDS:
            for name,degree in DIRECTIONS.items():
                rel=(az-degree+180)%360-180
                idx=np.flatnonzero((dist>=b*(1-TOL))&(dist<=b*(1+TOL))&(rel>=-SECTOR)&(rel<SECTOR))
                k=min(idx,key=lambda k:(abs(dist[k]-b),abs(rel[k]),ids[k])) if len(idx) else None
                got=pairs[(pairs.target_id==ids[i])&(pairs.band_km==b)&(pairs.direction==name)].iloc[0]
                assert got.n_candidates==len(idx) and got.source_id==(ids[k] if k is not None else '')
                checks+=1
    grid.to_csv(out/'grid_frame.csv',index=False,float_format='%.9f');g.to_csv(out/'land_grid.csv',index=False,float_format='%.9f');pairs.to_csv(out/'geometry_pairs.csv',index=False,float_format='%.9f')
    # An upload-ready polygon asset in the exact native equal-area coordinates.
    geo=gpd.GeoDataFrame(g[['cell_id','ix','iy','block_x','block_y']].copy(),geometry=shapely.box(g.ix.to_numpy()*STEP,g.iy.to_numpy()*STEP,(g.ix.to_numpy()+1)*STEP,(g.iy.to_numpy()+1)*STEP),crs=CRS)
    # GeoJSON is WGS84; Earth Engine reconstructs exact boxes from integer indices.
    geo=geo.to_crs(4326);geo.to_file(out/'land_grid.geojson',driver='GeoJSON')
    stats={'status':'GEOMETRY_ONLY_NO_ENVIRONMENTAL_OUTCOMES','source':'Natural Earth low-resolution bundled pyogrio test fixture; approximate land geometry, version unspecified, not a vegetation mask','source_hashes':parts,'grid_crs':CRS,'cell_area_km2':10000,'center_lat_range':[MINLAT,MAXLAT],'frame_cells':len(grid),'eligible_land_cells':len(g),'candidate_pair_slots':len(pairs),'populated_pair_slots':len(good),'complete_quartets':int(len(full)//4),'target_cells_all_three_quartets':int(full.groupby('target_id').size().eq(12).sum()),'spatial_blocks':int(g[['block_x','block_y']].drop_duplicates().shape[0]),'brute_force_checks':checks,'bands':[]}
    for b in BANDS:
        q=good[good.band_km==b];f=q[q.complete_quartet];stats['bands'].append(dict(band_km=b,available_slots=len(q),complete_quartets=len(f)//4,coverage=float(len(f)/4/len(g)),direction_counts={n:int((q.direction==n).sum()) for n in DIRECTIONS},min_dist=float(q.distance_km.min()),max_dist=float(q.distance_km.max()),complete_median_distance_by_direction={n:float(f[f.direction==n].distance_km.median()) for n in DIRECTIONS}))
    stats['file_sha256']={f.name:sha(f) for f in [out/'grid_frame.csv',out/'land_grid.csv',out/'geometry_pairs.csv',out/'land_grid.geojson']}
    (out/'geometry_receipt.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(json.dumps(stats,indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--land',type=Path,default=Path(pyogrio.__file__).parent/'tests/fixtures/naturalearth_lowres/naturalearth_lowres.shp');ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();build(a.land,a.out)
