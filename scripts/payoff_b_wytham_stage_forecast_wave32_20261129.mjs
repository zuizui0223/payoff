// Wave32. Normalized data only; raw archive mapping must be separately reviewed.
import {readFileSync} from 'node:fs';
const AVG=x=>x.reduce((a,b)=>a+b,0)/x.length;
function check(x,msg){if(!x)throw Error(msg)}

function iso(s){
 check(typeof s==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(s),"invalid ISO date");
 const t=Date.parse(s+"T00:00:00Z");check(Number.isFinite(t)&&new Date(t).toISOString().slice(0,10)===s,"invalid calendar date");return t/86400000;
}

function dates(year,start,end){const a=iso(year+"-"+start),b=iso(year+"-"+end);return Array.from({length:b-a+1},(_,i)=>new Date((a+i)*86400000).toISOString().slice(0,10))}

function median(x){check(x.length>0,"empty median");const s=x.slice().sort((a,b)=>a-b),n=s.length;return (s[Math.floor((n-1)/2)]+s[Math.floor(n/2)])/2}

function dayRel(s,year){return iso(s)-iso(year+"-04-01")}

function validYear(y){return Number.isInteger(y)&&y>=1965&&y<=2023}

function normalize(d){
 check(d&&Array.isArray(d.targets)&&Array.isArray(d.climate)&&Array.isArray(d.broods),"normalized arrays required");
 const H=new Map(),T=new Map(),B=new Map(),ids=new Set(),excluded={noTarget:[],incompleteWeather:[]};
 for(const x of d.targets){check(validYear(x.year)&&x.date?.slice(0,4)===String(x.year),"invalid target year");check(!H.has(x.year),"duplicate annual target");H.set(x.year,dayRel(x.date,x.year))}
 for(const x of d.climate){iso(x.date);check(Number.isFinite(x.mean_temperature),"invalid daily temperature");check(!T.has(x.date),"duplicate daily climate date");T.set(x.date,x.mean_temperature)}
 for(const x of d.broods){
  check(validYear(x.year)&&typeof x.id==="string"&&x.id.length>0&&!ids.has(x.id),"invalid or duplicate verified brood ID");
  ids.add(x.id);check(x.first_clutch_unmanipulated===true,"brood eligibility must be verified before normalization");
  check(x.lay?.slice(0,4)===String(x.year)&&x.hatch?.slice(0,4)===String(x.year),"brood dates must be same year");
  const lay=dayRel(x.lay,x.year),hatch=dayRel(x.hatch,x.year);check(hatch>lay,"nonpositive lay-to-hatch interval");
  if(!B.has(x.year))B.set(x.year,[]);B.get(x.year).push({lay,hatch});
 }
 const years=[];
 for(let y=1965;y<=2023;y++){
  if(!H.has(y)){excluded.noTarget.push(y);continue}
  const early=dates(y,"02-01","03-15"),late=dates(y,"03-16","04-15");
  if([...early,...late].some(x=>!T.has(x))){excluded.incompleteWeather.push(y);continue}
  years.push({year:y,H:H.get(y),early:AVG(early.map(x=>T.get(x))),late:AVG(late.map(x=>T.get(x)))});
 }
 return {years,B,excluded};
}

function olsPredict(train,test,keys){
 const columns=keys.map(k=>train.map(r=>r[k]));
 const means=columns.map(AVG),scales=columns.map((c,j)=>Math.sqrt(AVG(c.map(v=>(v-means[j])**2))));
 check(scales.every(s=>s>1e-10),"rank-deficient predictors");
 const X=[train.map(()=>1),...columns.map((c,j)=>c.map(v=>(v-means[j])/scales[j]))],q=[],R=X.map(()=>X.map(()=>0));
 const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
 for(let j=0;j<X.length;j++){let v=X[j].slice();for(let pass=0;pass<2;pass++)for(let i=0;i<j;i++){const t=dot(q[i],v);R[i][j]+=t;v=v.map((x,k)=>x-t*q[i][k])}const n=Math.sqrt(dot(v,v));check(n>1e-9,"rank-deficient training design");R[j][j]=n;q.push(v.map(x=>x/n))}
 const b=q.map(c=>dot(c,train.map(r=>r.H))),beta=b.slice();
 for(let i=b.length-1;i>=0;i--){for(let j=i+1;j<b.length;j++)beta[i]-=R[i][j]*beta[j];beta[i]/=R[i][i]}
 return dot(beta,[1,...keys.map((k,j)=>(test[k]-means[j])/scales[j])]);
}

function forecastSummary(rows){
 if(!rows.length)return {n:0};
 const G=AVG(rows.map(r=>r.delta**2)),gain=AVG(rows.map(r=>(r.H-r.m0)**2-(r.H-r.m1)**2)),cov=AVG(rows.map(r=>(r.H-r.m0)*r.delta));
 check(Math.abs(gain-(2*cov-G))<1e-8*Math.max(1,Math.abs(gain),Math.abs(cov),G),"finite-sample forecast identity");
 return {n:rows.length,MSE0:AVG(rows.map(r=>(r.H-r.m0)**2)),MSE1:AVG(rows.map(r=>(r.H-r.m1)**2)),signedGain:gain,meanSquaredInnovation:G,meanResidualInnovationProduct:cov,identityResidual:gain-2*cov+G,status:rows.length>=20?"DESCRIPTIVE_ONLY":"HOLD_LT20"};
}

function stageSummary(rows){
 const a=rows.filter(r=>r.stage);
 if(!a.length)return {nYears:0,status:"HOLD_LT20"};
 const x=a.map(r=>r.delta),y=a.map(r=>r.stage.meanAdjustment),mx=AVG(x),my=AVG(y),vx=AVG(x.map(z=>(z-mx)**2)),vy=AVG(y.map(z=>(z-my)**2));
 const corr=a.length>=20&&vx>1e-12&&vy>1e-12?AVG(x.map((z,i)=>(z-mx)*(y[i]-my)))/Math.sqrt(vx*vy):null;
 return {nYears:a.length,nBroods:a.reduce((s,r)=>s+r.stage.n,0),meanInitialMSE:AVG(a.map(r=>r.stage.initialMSE)),meanFinalMSE:AVG(a.map(r=>r.stage.finalMSE)),meanSignedMSEChange:AVG(a.map(r=>r.stage.deltaMSE)),innovationAdjustmentCorrelation:corr,status:a.length>=20?"DESCRIPTIVE_ONLY":"HOLD_LT20"};
}

function stageOf(rows,H,lag){
 if(!rows.length)return null;
 const initial=rows.map(b=>b.lay+lag+10-H),final=rows.map(b=>b.hatch+10-H);
 return {n:rows.length,meanInitialError:AVG(initial),meanFinalError:AVG(final),initialMSE:AVG(initial.map(x=>x*x)),finalMSE:AVG(final.map(x=>x*x)),deltaMSE:AVG(final.map((x,i)=>x*x-initial[i]*initial[i])),meanAdjustment:AVG(rows.map(b=>b.hatch-b.lay-lag))};
}

function analyze(input){
 const {years,B,excluded}=normalize(input),rows=[],forecastHolds=[];
 for(const t of years){
  const train=years.filter(r=>r.year<t.year);
  if(train.length<15){forecastHolds.push({year:t.year,reason:"fewer than 15 earlier complete target years"});continue}
  let m0,m1;try{m0=olsPredict(train,t,["year","early"]);m1=olsPredict(train,t,["year","early","late"])}catch(e){forecastHolds.push({year:t.year,reason:String(e.message)});continue}
  const prior=[...B].filter(([year,v])=>year<t.year&&v.length).map(([year,v])=>median(v.map(b=>b.hatch-b.lay)));
  const lag=prior.length>=10?median(prior):null,bb=B.get(t.year)||[],cut0=dayRel(t.year+"-03-15",t.year),cut1=dayRel(t.year+"-04-15",t.year),targetLater=t.H>cut1;
  const subset=bb.filter(b=>b.lay>cut0&&b.lay<=cut1&&b.hatch>cut1);
  rows.push({...t,m0,m1,delta:m1-m0,nTrain:train.length,lastTrainYear:train.at(-1).year,targetLater,nBroods:bb.length,nAtRisk:subset.length,nPriorBroodYears:prior.length,lag,
   stage:targetLater&&lag!==null?stageOf(subset,t.H,lag):null,allPairedStage:lag!==null?stageOf(bb,t.H,lag):null});
 }
 const primary=rows.filter(r=>r.targetLater);
 return {status:"OBSERVATIONAL_DIAGNOSTIC_ONLY",directWave31:"NOT_IDENTIFIED",excluded,forecastHolds,rows,forecastPrimary:forecastSummary(primary),forecastAllYears:forecastSummary(rows),stagePrimary:stageSummary(primary),stageAllPaired:stageSummary(rows.map(r=>({...r,stage:r.allPairedStage}))),chronologyExcluded:rows.filter(r=>!r.targetLater).map(r=>r.year)};
}

function fixture(){
 const targets=[],climate=[],broods=[];
 for(let y=1965;y<=2023;y++){
  const e=3+Math.sin(y*.73),l=6+Math.cos(y*.37);
  for(const date of dates(y,"02-01","03-15"))climate.push({date,mean_temperature:e});
  for(const date of dates(y,"03-16","04-15"))climate.push({date,mean_temperature:l});
  const t=iso(y+"-04-01")+Math.round(52+.02*(y-1965)-3*e-2*l);
  const date=new Date(t*86400000).toISOString().slice(0,10);
  targets.push({year:y,date});broods.push({year:y,id:"synthetic"+y,lay:y+"-04-10",hatch:y+"-05-05",first_clutch_unmanipulated:true});
 }
 return {targets,climate,broods};
}

function selfTest(){
 let n=0;const ok=(x,m)=>{check(x,m);n++},d=fixture(),a=analyze(d);
 ok(a.rows.length===44&&a.rows[0].year===1980,"past minimum training");
 ok(a.rows.every(r=>r.lastTrainYear<r.year),"no future training");
 ok(a.forecastPrimary.n===44&&a.stagePrimary.nYears===44,"synthetic eligibility");
 ok(a.forecastPrimary.signedGain>0,"known signal recovered");
 ok(a.rows.every(r=>r.lag===25&&Math.abs(r.stage.deltaMSE)<1e-12),"fixed interval zero stage change");
 const changed=fixture();changed.targets.find(t=>t.year===2023).date="2023-05-30";changed.broods.find(t=>t.year===2023).hatch="2023-05-10";
 const b=analyze(changed);
 ok(a.rows.every((r,i)=>r.m0===b.rows[i].m0&&r.m1===b.rows[i].m1&&r.lag===b.rows[i].lag),"outcome edits cannot alter same-year or prior forecasts and lag");
 const missing=fixture();missing.climate=missing.climate.filter(t=>t.date!=="1981-03-01");ok(analyze(missing).excluded.incompleteWeather.includes(1981),"missing daily coverage");
 const duplicate=fixture();duplicate.targets.push(duplicate.targets[0]);try{analyze(duplicate);throw Error("not rejected")}catch(e){ok(e.message==="duplicate annual target","duplicate target rejected")}
 const invalid=fixture();invalid.broods[0].first_clutch_unmanipulated=false;try{analyze(invalid);throw Error("not rejected")}catch(e){ok(e.message.includes("eligibility"),"unverified brood rejected")}
 const post=fixture();post.targets.find(t=>t.year===2023).date="2023-04-15";const p=analyze(post);ok(p.chronologyExcluded.includes(2023)&&p.forecastPrimary.n===43&&p.forecastAllYears.n===44,"posttarget not primary");
 ok(a.directWave31==="NOT_IDENTIFIED"&&a.stagePrimary.innovationAdjustmentCorrelation===null,"no false identification or zero variance correlation");
 return {status:"SYNTHETIC_SOFTWARE_TEST_ONLY",assertions:n,forecastRows:a.rows.length,realSourceRowsRead:0};
}
if(process.argv[2]==="--self-test")console.log(JSON.stringify(selfTest(),null,2));
else if(process.argv[2]==="--normalized"&&process.argv[3]){
 const d=JSON.parse(readFileSync(process.argv[3],"utf8"));
 check(d.sourceAudit?.status==="REVIEWED_NORMALIZATION"&&d.sourceAudit?.doi==="10.5061/dryad.51c59zwjn"&&typeof d.sourceAudit?.receipt==="string"&&d.sourceAudit.receipt.length>0,"HOLD: reviewed original data normalization receipt required; flag alone is not independent authentication");
 console.log(JSON.stringify({...analyze(d),sourceAudit:d.sourceAudit},null,2));
}else{console.error("Usage: node script.mjs --self-test | --normalized reviewed_input.json");process.exitCode=2;}
