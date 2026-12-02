// PAYOFF Macro03: pilot only. Paste into https://code.earthengine.google.com/
// Select your authorized Earth Engine project. Run, inspect console, then start
// all three tasks manually. This does not submit tasks automatically.
// No replacement of prior geometry, thresholds, products, or year.
var year = 2017;
var schema = 'PAYOFF_MACRO03_EDITOR_V1';
var GRID_SHA = '1406cd6925cef1dc5a6419fc450903026508ffeaf4fe937f877d264f0c406686';
var PAIR_SHA = '09134347d93edb7e4a23edf7a4861535843bf849b210f64291610704440a45b4';
var PH = 'MODIS/061/MCD12Q2', LC = 'MODIS/061/MCD12Q1', CL = 'ECMWF/ERA5_LAND/DAILY_AGGR';
var CRS = 'EPSG:6933', STEP = 100000;
var cells = [[0,49],[1,53],[3,50],[5,51],[6,56],[7,42],[10,54],[16,55],[23,53],[25,51],[26,46],[26,55],[28,52],[29,54],[29,56],[32,55],[33,57],[35,53],[39,59],[40,51],[42,55],[42,58],[46,52],[48,56],[49,54],[51,49],[52,51],[52,53],[52,55],[55,53],[56,45],[57,40],[58,52],[59,38],[61,47],[62,48],[63,41],[63,45],[64,51],[66,45],[67,43],[67,47],[68,50],[69,45],[70,53],[71,47],[74,45],[75,40],[76,43],[76,47],[76,55],[78,45],[79,47],[80,49],[80,51],[81,51],[82,47],[84,45],[84,56],[86,40],[86,50],[89,50],[90,50],[91,48],[92,50],[92,52],[93,51],[93,54],[94,46],[95,50],[95,58],[97,42],[98,50],[99,52],[101,45],[102,53],[104,49],[104,51],[105,51],[105,53],[105,55],[108,53],[109,56],[110,57],[111,52],[114,51],[116,44],[116,55],[117,51],[117,52],[120,50],[120,52],[120,54],[122,48],[123,52],[126,51],[128,58],[130,57],[-1,47],[-1,51],[-2,45],[-3,49],[-5,47],[-9,45],[-63,52],[-64,61],[-68,58],[-70,53],[-70,59],[-71,57],[-73,48],[-74,54],[-74,56],[-74,58],[-77,53],[-77,55],[-80,58],[-83,58],[-85,53],[-86,53],[-86,57],[-88,48],[-89,54],[-89,56],[-89,58],[-92,57],[-93,45],[-93,59],[-95,58],[-96,42],[-97,56],[-98,47],[-99,61],[-100,49],[-101,45],[-101,53],[-102,51],[-103,49],[-104,47],[-104,53],[-106,49],[-108,47],[-113,45],[-127,63],[-127,68],[-135,66],[-139,65],[-141,66],[-144,65],[-147,64],[-149,65],[-150,63],[-150,67],[-153,61],[-153,66],[-161,66]];
var targets = ["x+000_y+049","x+029_y+054","x+052_y+053","x+066_y+045","x+079_y+047","x+092_y+050","x+105_y+053","x+120_y+052","x-074_y+056","x-089_y+056","x-103_y+049","x-144_y+065"];
function signed(n) { return (n < 0 ? '-' : '+') + ('000' + Math.abs(n)).slice(-3); }
function id(c) { return 'x' + signed(c[0]) + '_y' + signed(c[1]); }
function require(ok, msg) { if (!ok) throw Error('HOLD: ' + msg); }
var ids = cells.map(id).sort();
require(ids.length === 156 && ids.every(function(v,i){return i===0 || v!==ids[i-1];}), 'pilot cell count or duplicate');
require(targets.length === 12 && targets.every(function(v){return ids.indexOf(v)>=0;}), 'pilot targets');
var runId = 'r' + new Date().toISOString().replace(/[-:.TZ]/g, '');
var folder = 'PAYOFF_macro03_pilot';
var prefix = 'payoff_macro03_pilot_' + runId + '_';
var fc = ee.FeatureCollection(cells.map(function(c) {
  var x=c[0]*STEP,y=c[1]*STEP;
  return ee.Feature(ee.Geometry.Rectangle([x,y,x+STEP,y+STEP],CRS,false), {cell_id:id(c),run_id:runId,year:year,schema:schema});
}));
function annual(collection,y,bands) {
  var q=ee.ImageCollection(collection).filterDate(y+'-01-01',(y+1)+'-01-01');
  var ix=q.aggregate_array('system:index').getInfo();
  require(ix.length===1,collection+' '+y+' image count');
  var im=ee.Image(q.first()),actual=im.bandNames().getInfo();
  require(bands.every(function(b){return actual.indexOf(b)>=0;}),collection+' bands');
  return {im:im,index:ix[0]};
}
function iso(ms){return new Date(ms).toISOString().slice(0,10);}
var dates=[];
for(var ms=Date.UTC(year,0,1);ms<Date.UTC(year,6,1);ms+=86400000) dates.push(iso(ms));
var l=annual(LC,2001,['LC_Type1']);
var p=annual(PH,year,['Greenup_1','NumCycles','QA_Detailed_1','QA_Overall_1']);
var col=ee.ImageCollection(CL).filterDate(year+'-01-01',year+'-07-01').sort('system:time_start');
var actualDates=col.aggregate_array('system:time_start').getInfo().map(iso);
var climateIndices=col.aggregate_array('system:index').getInfo();
require(actualDates.join('|')===dates.join('|') && climateIndices.length===dates.length,'daily date census');
require(ee.Image(col.first()).bandNames().getInfo().indexOf('temperature_2m')>=0,'temperature band');
var lc=l.im.select('LC_Type1'),im=p.im;
var doy=im.select('Greenup_1').subtract(Date.UTC(year,0,1)/86400000).add(1);
var qa=im.select('QA_Detailed_1').bitwiseAnd(3);
var natural=lc.gte(1).and(lc.lte(11)).unmask(0,false);
var classified=lc.gte(1).and(lc.lte(17)).unmask(0,false);
var valid=natural.and(im.select('NumCycles').eq(1)).and(qa.lte(1)).and(im.select('QA_Overall_1').lte(1)).and(doy.gte(1)).and(doy.lte(dates.length)).unmask(0,false);
var best=valid.and(qa.eq(0)).and(im.select('QA_Overall_1').eq(0)).unmask(0,false);
var phFields=['lc_area_m2','natural_area_m2','valid_area_m2','greenup_day_area','best_area_m2'];
var phStack=ee.Image.cat([classified,natural,valid,doy.unmask(0,false).multiply(valid),best]).multiply(250000).rename(phFields);
var phTable=phStack.reduceRegions({collection:fc,reducer:ee.Reducer.sum(),crs:CRS,crsTransform:[500,0,0,0,-500,0],tileScale:4});
var clFields=[];
dates.forEach(function(d){var s=d.replace(/-/g,'');clFields.push('T_'+s,'V_'+s);});
var clStack=col.map(function(img){
  img=ee.Image(img);
  var t=img.select('temperature_2m').subtract(273.15).rename('T');
  return t.addBands(t.mask().unmask(0,false).rename('V')).copyProperties(img,['system:time_start']);
}).toBands().rename(clFields);
var clTable=clStack.reduceRegions({collection:fc,reducer:ee.Reducer.mean(),crs:CRS,crsTransform:[10000,0,0,0,-10000,0],tileScale:4});
var manifest={schema:schema,run_id:runId,year:year,grid_sha256:GRID_SHA,pairs_sha256:PAIR_SHA,cell_ids:ids.join('|'),target_ids:targets.join('|'),phenology_collection:PH,landcover_collection:LC,climate_collection:CL,landcover_image_index:l.index,phenology_image_index:p.index,climate_dates:dates.join('|'),climate_indices:climateIndices.join('|'),crs:CRS,phenology_scale_m:500,climate_scale_m:10000,climate_notice:'Contains modified Copernicus Climate Change Service Information [2017]. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus Information or Data it contains.'};
function makeTask(kind,table,fields){
  var name=prefix+kind+'_'+year;
  // Strip geometry: CSV contains only declared fields.
  var data=table.map(function(f){return ee.Feature(null,f.toDictionary(fields));});
  Export.table.toDrive({collection:data,description:name,folder:folder,fileNamePrefix:name,fileFormat:'CSV',selectors:fields});
}
var common=['cell_id','run_id','year','schema'];
makeTask('phenology',phTable,common.concat(phFields));
makeTask('temperature',clTable,common.concat(clFields));
makeTask('manifest',ee.FeatureCollection([ee.Feature(null,manifest)]),Object.keys(manifest));
print('Metadata preflight PASS; no task submitted yet. Start all three tasks in Tasks tab.',runId,ids.length,dates.length);
print('Drive folder',folder,'file prefix',prefix);
Map.setCenter(0,50,3);Map.addLayer(fc.style({color:'1666cc',fillColor:'00000000'}),{},'Frozen pilot cells');
