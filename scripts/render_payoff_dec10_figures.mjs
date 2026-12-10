// Deterministic figure renderer. Node.js, standard library only.
// Uses compact result receipts; not an independent refit.
import fs from "node:fs";
import path from "node:path";
const paths={
  "m30": "data/payoff_macro30_eighteen_site_cost_aware_results_20261208.json",
  "m35": "data/payoff_macro35_retention_decomposition_results_20261209.json",
  "m36": "data/payoff_macro36_environment_alignment_results_20261209.json",
  "m38": "data/payoff_macro38_resource_deadline_results_20261209.json",
  "m39": "data/payoff_macro39_resource_information_results_20261210.json",
  "m42": "data/payoff_macro42_factorial_identification_results_20261210.json"
};
function render(d){
const C={ink:"#1f2937",muted:"#4b5563",grid:"#d1d5db",blue:"#356b8c",teal:"#278477",red:"#a65448",light:"#e5e7eb"};
const esc=x=>String(x).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const txt=(x,y,s,o={})=>`<text x="${x}" y="${y}" font-size="${o.size||14}" text-anchor="${o.anchor||"start"}" fill="${o.fill||C.ink}"${o.bold?' font-weight="bold"':""}>${esc(s)}</text>`;
const line=(x,y,X,Y,stroke=C.grid,w=1,dash="")=>`<line x1="${x}" y1="${y}" x2="${X}" y2="${Y}" stroke="${stroke}" stroke-width="${w}"${dash?` stroke-dasharray="${dash}"`:""}/>`;
const rect=(x,y,w,h,fill,stroke="none",rx=0)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${stroke}"/>`;
const circle=(x,y,fill,r=4)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"/>`;
const poly=(p,c)=>`<polyline points="${p.map(v=>v.join(",")).join(" ")}" fill="none" stroke="${c}" stroke-width="2.5"/>`;
const svg=(title,desc,H,body)=>`<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="${H}" viewBox="0 0 1000 ${H}" font-family="Arial, Helvetica, sans-serif"><title>${esc(title)}</title><desc>${esc(desc)}</desc>${rect(0,0,1000,H,"#ffffff")}${txt(25,32,title,{size:21,bold:true})}${body}</svg>\n`;
const fx=x=>x.toFixed(2);
let f2=txt(35,70,"A  Information value at fixed earliest arrival",{bold:true,size:16})+txt(540,70,"B  Optimal expected loss: fixed 2 × 2 witness",{bold:true,size:16});
let xq=q=>75+(q-.5)*790,yv=v=>345-v*2.3;
for(let v of [0,25,50,75,100]){f2+=line(75,yv(v),470,yv(v))+txt(65,yv(v)+5,v,{anchor:"end",size:12})}
for(let q of [.5,.6,.7,.8,.9,1])f2+=line(xq(q),345,xq(q),350,C.ink)+txt(xq(q),367,q.toFixed(1),{anchor:"middle",size:12});
f2+=line(75,115,75,345,C.ink)+line(75,345,470,345,C.ink)+txt(273,389,"Cue accuracy q",{anchor:"middle"})+txt(75,96,"Cue value (days²)",{size:12,fill:C.muted});
const cc=[[110,C.teal],[120,C.blue],[125,C.red],[130,"#7b828d"]];
for(let [b,c] of cc){let pts=[];for(let i=0;i<=100;i++){let q=.5+i*.005,s=10*(2*q-1),z=b-120,v=(Math.max(s-z,0)**2+Math.max(-s-z,0)**2)/2-Math.max(-z,0)**2;pts.push([xq(q).toFixed(2),yv(v).toFixed(2)])}f2+=poly(pts,c)}
cc.forEach(([b,c],i)=>{let x=80+(i%2)*190,y=421+Math.floor(i/2)*22;f2+=line(x,y-4,x+22,y-4,c,3)+txt(x+30,y,`b = ${b} days`,{size:12})});
const risk=d.m39.witness; if(risk.interaction!==55.5)throw Error("witness");
const riskRows=[["Tight • poor",risk.tight_risks[0],C.red],["Tight • rich",risk.tight_risks[1],C.red],["Relaxed • poor",risk.relaxed_risks[0],C.teal],["Relaxed • rich",risk.relaxed_risks[1],C.teal]];
riskRows.forEach(([n,v,c],i)=>{let y=132+i*59;f2+=txt(540,y+14,n,{size:13})+rect(670,y,v*2.08,22,c)+txt(679+v*2.08,y+16,v.toFixed(1),{size:13})});
f2+=line(670,370,940,370,C.ink)+[0,50,100].map(v=>txt(670+v*2.08,390,v,{anchor:"middle",size:12})).join("")+txt(805,414,"Squared timing loss (days²)",{anchor:"middle",size:13})+txt(540,447,"Interaction = +55.5 days²",{bold:true,size:15})+txt(25,484,"Synthetic model; target dates 110 / 130, equal priors. Parameters are not fitted to birds.",{size:13,fill:C.muted});
let f3=txt(35,70,"A  Hypothetical policy loss",{bold:true,size:16})+txt(530,70,"B  Origin-temperature gain over cost-aware climatology",{bold:true,size:16});
const m=d.m30.r4_14;const pol=[["Cost-aware climatology",m.climatology_loss,C.teal],["Cost-aware trend",m.trend_loss,C.blue],["Fixed historical median",m.median_loss,C.blue],["Cost-aware origin",m.origin_loss,C.red],["Symmetric origin",m.symmetric_origin_loss,"#7b828d"]];
pol.forEach(([n,v,c],i)=>{let y=112+60*i;f3+=txt(35,y,n,{size:13})+rect(35,y+8,v*1.86,20,c)+txt(45+v*1.86,y+24,v.toFixed(1),{size:13})});
f3+=line(35,420,444,420,C.ink)+[0,50,100,150,200].map(v=>txt(35+v*1.86,438,v,{anchor:"middle",size:12})).join("")+txt(239,459,"Assumed squared loss (days²)",{anchor:"middle",size:13})+txt(35,91,"Ratio 4; decision 14 days earlier",{size:12,fill:C.muted});
const gains=d.m30.all_origin_climatology;
if(gains.length!==12||gains.some(x=>x[2]>=0)||gains.filter(x=>x[8]<0).length!==11)throw Error("policy comparator mismatch");
[0,7,14,21].forEach((v,i)=>f3+=txt(637+i*85,109,`${v} d`,{anchor:"middle",size:13}));
[.25,1,4].forEach((v,i)=>f3+=txt(574,169+i*85,`r = ${v}`,{anchor:"end",size:13}));
gains.forEach(row=>{let j=[0,7,14,21].indexOf(row[1]),i=[.25,1,4].indexOf(row[0]),x=595+j*85,y=125+i*85,op=.14+.78*Math.abs(row[2])/48;f3+=rect(x,y,82,81,`rgba(166,84,72,${op.toFixed(3)})`,"#ffffff")+txt(x+41,y+36,row[2].toFixed(1),{anchor:"middle",bold:true,fill:op>.65?"#ffffff":C.ink})+txt(x+41,y+57,row[8]<0?"LOO < 0":"LOO ±",{anchor:"middle",size:11,fill:op>.65?"#ffffff":C.ink})});
f3+=txt(765,396,"Decision offset before original cutoff",{anchor:"middle",size:13})+txt(530,425,"Negative = origin policy worse; LOO = leave one site out.",{size:12,fill:C.muted})+txt(25,492,"18 QA-supported destinations; 114 target-years. Equal-site means. Assumed costs and travel, not fitness.",{size:13,fill:C.muted});
let f4=txt(35,70,"A  Within population-year calendar timing",{bold:true,size:16})+txt(35,94,"Variance partition by stage",{size:13,fill:C.muted})+txt(535,70,"B  Within route-pair/year environmental phase",{bold:true,size:16})+txt(535,94,"Wigeon: same 224 transitions, two reconstructions",{size:13,fill:C.muted});
const mx=v=>165+v*175;for(let v of [0,.5,1,1.5,2])f4+=line(mx(v),120,mx(v),316)+txt(mx(v),338,v.toFixed(1),{anchor:"middle",size:12});
const stage=["Fall","Nonbreeding","Spring"];d.m36.global_within_population_year.forEach((row,i)=>{let y=135+i*67;f4+=txt(35,y+17,stage[i],{size:13})+rect(mx(0),y,row[3]*175,26,C.blue)+rect(mx(row[3]),y,row[4]*175,26,"#b8c0c9")+txt(mx(row[2])+7,y+18,row[2].toFixed(3),{size:12})+txt(35,y+39,`β = ${row[1].toFixed(3)}`,{size:12,fill:C.muted})});
f4+=line(mx(1),117,mx(1),316,C.ink,1.5,"5 4")+txt(340,361,"Output/input variance ratio",{anchor:"middle",size:13})+rect(35,380,15,12,C.blue)+txt(57,391,"Retained β²",{size:12})+rect(185,380,15,12,"#b8c0c9")+txt(208,391,"Residual / input variance",{size:12});
const px=v=>665+v*185;
for(let v of [0,.5,1,1.5])f4+=line(px(v),120,px(v),316)+txt(px(v),338,v.toFixed(1),{anchor:"middle",size:12});
const w=d.m36.wigeon_variance.filter(x=>x[1]==="pair_year");w.forEach((row,i)=>{let y=136+i*86;f4+=txt(535,y+12,row[0].toUpperCase(),{size:13,bold:true})+rect(px(0),y,row[4]*185,17,C.blue)+txt(px(row[4])-7,y+13,row[4].toFixed(3),{size:12,anchor:"end",fill:"#ffffff"})+rect(px(0),y+25,row[5]*185,17,C.red)+txt(px(row[5])+7,y+38,row[5].toFixed(3),{size:12})});
f4+=line(px(1),117,px(1),316,C.ink,1.5,"5 4")+txt(805,361,"Coefficient or variance ratio",{anchor:"middle",size:13})+rect(535,380,15,12,C.blue)+txt(557,391,"Retention β",{size:12})+rect(665,380,15,12,C.red)+txt(688,391,"Output/input variance",{size:12});
f4+=line(25,416,975,416)+txt(35,443,"C  Repeated-individual sensitivity (peer-adjusted, same 95 cycles / 46 birds)",{bold:true,size:16});
d.m36.global_peer_adjusted_individual.forEach((row,i)=>{let x=35+i*310;f4+=rect(x,462,288,64,"#f3f4f6","none",4)+txt(x+12,484,stage[i],{bold:true,size:13})+txt(x+12,507,`β ${row[1].toFixed(3)}   •   variance ratio ${row[2].toFixed(3)}`,{size:13})});
f4+=txt(25,557,"Calendar sample: 1,793 cycles / 78 species; 69 species contribute within-year variation.",{size:12,fill:C.muted})+txt(25,576,"Descriptive moments, not controller gains or measured resource adaptation. Dashed line = 1.",{size:12,fill:C.muted});
let f5=txt(35,70,"A  Food access: confirmed early departure",{bold:true,size:16})+txt(535,70,"B  Difference in day-14 confirmed departure",{bold:true,size:16});
const x5=v=>155+v*395;for(let v of [0,.25,.5,.75,1])f5+=line(x5(v),112,x5(v),315)+txt(x5(v),337,`${v*100}%`,{anchor:"middle",size:12});
d.m38.primary.rows.forEach((row,i)=>{let y=138+i*70;f5+=txt(35,y+5,`${row[0]} h food`,{size:13})+line(x5(row[4]),y,x5(row[5]),y,C.teal,7)+circle(x5(row[4]),y,C.teal,5)+line(x5(row[5]),y-8,x5(row[5]),y+8,C.teal,2)+txt(x5(row[4]),y+25,(row[4]*100).toFixed(1)+"%",{anchor:"middle",size:12})});
f5+=txt(35,365,"Dot: confirmed; segment: missing-event possibilities.",{size:12,fill:C.muted});
const xp=v=>756+v*285;for(let v of [-.5,0,.5,.75])f5+=line(xp(v),112,xp(v),315,v===0?C.ink:C.grid,v===0?1.5:1,v===0?"5 4":"")+txt(xp(v),337,`${v*100}`,{anchor:"middle",size:12});
const contrasts=d.m38.contrast_24_vs_12.rows.filter(x=>x[1]===14&&["dual_tagged","dual_tagged_strict_jul","archive_roster"].includes(x[0]));
contrasts.forEach((row,i)=>{let y=138+i*70;const labels=["59 tagged","Strict dates","88 archive rows"];f5+=txt(535,y+5,labels[i],{size:12})+line(xp(row[3]),y,xp(row[4]),y,C.red,4)+circle(xp(row[2]),y,C.red,5)+line(xp(row[3]),y-7,xp(row[3]),y+7,C.red,1.5)+line(xp(row[4]),y-7,xp(row[4]),y+7,C.red,1.5)+txt(xp(row[2]),y+23,(row[2]*100).toFixed(1),{anchor:"middle",size:12})});
f5+=txt(805,360,"24 h minus 12 h (percentage points)",{anchor:"middle",size:13})+line(25,390,975,390)+txt(35,420,"C  Direct joint test — proposed, not performed",{bold:true,size:16});
const labels=[["Tight / poor","Tight / rich"],["Relaxed / poor","Relaxed / rich"]];
labels.forEach((row,i)=>row.forEach((n,j)=>{let x=35+j*215,y=442+i*54;f5+=rect(x,y,200,43,"#f3f4f6",C.grid,4)+txt(x+100,y+26,n,{anchor:"middle",size:13,bold:true})}));
f5+=txt(500,461,"Independent resource and cue assignments",{bold:true,size:14})+txt(500,486,"Common measured target; actual timing loss",{size:13})+txt(500,511,"I = tight rich − relaxed rich − tight poor + relaxed poor",{size:13})+txt(25,567,"A–B: selected release cohort, equal aviary/year weights; bounds are not confidence intervals.",{size:12,fill:C.muted})+txt(25,586,"C: synthetic design from Macro42; no causal resource × information effect estimated.",{size:12,fill:C.muted});
return {
"figure2_resource_cue.svg":svg("Feasible timing changes the value of information","Macro39 synthetic binary risk witness, not empirical estimates.",506,f2),
"figure3_policy_comparators.svg":svg("Cost adaptation does not establish additional cue gain","Macro30 equal-site receipt, all twelve cost-offset cells.",514,f3),
"figure4_retention_alignment.svg":svg("Retention is not variance convergence","Macro35–36 weighted calendar and phase moments, separate samples.",594,f4),
"figure5_resource_test.svg":svg("Resource access, observation bounds and the missing joint test","Macro38 selected released cohort and Macro42 proposed design.",606,f5)};
}
const data=Object.fromEntries(Object.entries(paths).map(([k,p])=>[k,JSON.parse(fs.readFileSync(p,"utf8"))]));
const out="figures/payoff_b_dec10";fs.mkdirSync(out,{recursive:true});for(const [n,s] of Object.entries(render(data)))fs.writeFileSync(path.join(out,n),s);
