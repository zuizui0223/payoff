// Wave 31: finite-state projection and partial correction audit. Synthetic only.
function assert(ok,msg){if(!ok)throw Error(msg)}

function states(n,target){return Array.from({length:2**n},(_,i)=>{const x=Array.from({length:n},(_,j)=>(i&(1<<j))?1:-1);return {i,x,H:target(x)}})}

function mean(v){return v.reduce((s,x)=>s+x,0)/v.length}

function forecast(S,mask){
 const groups=new Map();
 for(const s of S){const key=s.i&mask;if(!groups.has(key))groups.set(key,[]);groups.get(key).push(s.H)}
 const means=new Map([...groups].map(([k,v])=>[k,mean(v)]));
 return S.map(s=>means.get(s.i&mask));
}

function moments(S,m0,m1,mb){
 const H=S.map(s=>s.H),d=m1.map((v,i)=>v-m0[i]),e0=m0.map((v,i)=>v-H[i]),e1=m1.map((v,i)=>v-H[i]),eb=mb.map((v,i)=>v-H[i]);
 const G=mean(d.map(v=>v*v)),C=mean(d.map((v,i)=>v*mb[i])),R0=mean(e0.map(v=>v*v)),R1=mean(e1.map(v=>v*v)),RB=mean(eb.map(v=>v*v));
 return {H,d,e0,e1,eb,G,C,R0,R1,RB};
}

function contrast(m,alphaA,alphaB){
 const {H,d,e0,e1,eb,G,C,R0,R1,RB}=m;
 const M0=mean(e0.map((v,i)=>(alphaA*v-alphaB*eb[i])**2));
 const M1=mean(e1.map((v,i)=>(alphaA*v-alphaB*eb[i])**2));
 const theory=alphaA*(2*alphaB-alphaA)*G-2*alphaA*alphaB*C;
 const ownA0=alphaA**2*R0,ownA1=alphaA**2*R1;
 return {alphaA,alphaB,M0,M1,delta:M1-M0,theory,ownA0,ownA1,ownAchange:ownA1-ownA0,ownB:alphaB**2*RB};
}

function group(old,next,b){if((b&old)===b)return "B_subset_old_A";if((b&next)===next)return "B_contains_new_A";return "other"}

function sign(x,tol=1e-9){return x>tol?"positive":x< -tol?"negative":"zero"}

function run(){
 const S=states(4,([x,y,z,w])=>4*x+3*y+2*z+1.5*w+1.2*x*y-.8*y*w);
 const F=Array.from({length:16},(_,i)=>forecast(S,i));
 const alphas=[0,.25,.5,.75,1],groups={};
 let pairs=0,contexts=0,checks=0,maxError=0,maxProjectionError=0,maxNestedError=0,maxContainsError=0;
 const infoContexts=[];
 for(let a0=0;a0<16;a0++)for(let a1=0;a1<16;a1++)if(a0!==a1&&(a0&a1)===a0){
  pairs++;
  for(let b=0;b<16;b++){
   contexts++;
   const m=moments(S,F[a0],F[a1],F[b]),cl=group(a0,a1,b);
   maxProjectionError=Math.max(maxProjectionError,Math.abs(m.R0-m.R1-m.G),Math.abs(mean(m.d.map((v,i)=>v*F[a0][i]))),Math.abs(mean(m.d.map((v,i)=>v*m.H[i]))-m.G));
   if(!groups[cl])groups[cl]={contexts:0,comparisons:0,positive:0,negative:0,zero:0,zeroGainContexts:0};
   const acc=groups[cl];acc.contexts++;if(m.G<1e-12)acc.zeroGainContexts++;
   let ct={positive:0,negative:0,zero:0};
   for(const aa of alphas)for(const ab of alphas){
    const c=contrast(m,aa,ab);checks++;acc.comparisons++;
    const err=Math.abs(c.delta-c.theory);maxError=Math.max(maxError,err);
    const s=sign(c.delta);acc[s]++;ct[s]++;
    assert(Math.abs(c.ownAchange+aa*aa*m.G)<1e-10,"own risk identity");
    if(cl==="B_subset_old_A"){maxNestedError=Math.max(maxNestedError,Math.abs(m.C),Math.abs(c.delta-aa*(2*ab-aa)*m.G));assert(s===sign(aa*(2*ab-aa)*m.G),"nested sign")}
    if(cl==="B_contains_new_A"){maxContainsError=Math.max(maxContainsError,Math.abs(m.C-m.G),Math.abs(c.delta+aa*aa*m.G));assert(s===sign(-aa*aa*m.G),"contains sign")}
   }
   infoContexts.push({oldMask:a0,newMask:a1,bMask:b,group:cl,G:m.G,C:m.C,Rold:m.R0,Rnew:m.R1,RB:m.RB,signs:ct});
  }
 }
 assert(pairs===65&&contexts===1040&&checks===26000,"count");
 assert(Math.max(maxError,maxProjectionError,maxNestedError,maxContainsError)<1e-10,"identity");
 const W=states(3,([x,y,z])=>4*x+3*y+2*z),w=[];
 for(const [label,b,aa,ab] of [["equal_recourse",1,.8,.8],["B_strong_recourse",1,.8,.2],["boundary",1,.8,.4],["B_knows_innovation",3,.8,.8],["A_full_correction",1,0,.8]]){
  const m=moments(W,forecast(W,1),forecast(W,3),forecast(W,b)),c=contrast(m,aa,ab);
  w.push({label,bMask:b,G:m.G,C:m.C,Rold:m.R0,Rnew:m.R1,RB:m.RB,...c});
 }
 const e=w[0],k=.75,payoff={k,ownA:-e.ownAchange-k*e.delta,ownB:-k*e.delta,sum:-e.ownAchange-2*k*e.delta,note:"secondary algebraic comparison under fixed calibrated forecast policy and cost-free correction; not equilibrium or demographic fitness"};
 assert(Math.abs(e.delta-5.76)<1e-10&&Math.abs(w[1].delta+2.88)<1e-10&&Math.abs(w[2].delta)<1e-10&&Math.abs(w[3].delta+5.76)<1e-10,"witness");
 return {status:"SYNTHETIC_ONLY",registered_design_commit:"84e838877343451d608125d692e0146f5f42f78e",pairs,contexts,checks,groups,maxError,maxProjectionError,maxNestedError,maxContainsError,witness:w,secondaryPayoff:payoff,infoContexts};
}
console.log(JSON.stringify(run(),null,2));
