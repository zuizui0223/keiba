// Research-only coupled evaluation modes.
import {writeFileSync,mkdirSync,readFileSync} from 'node:fs';
import {dirname} from 'node:path';
const cfg={
  "seed": 20261129,
  "n": 8,
  "batches": 60,
  "batch": 12,
  "initial": 10,
  "delta": 4,
  "beta": 2,
  "rho": 0.85,
  "reps": 128,
  "bridgeReps": 256,
  "lambda": [
    0.8,
    1.5,
    3
  ],
  "omega": [
    0,
    0.1,
    0.2,
    0.3333333333333333,
    0.5,
    0.6666666666666666,
    0.8,
    0.9,
    1
  ],
  "checkpoints": [
    10,
    30,
    60
  ],
  "contexts": {
    "uniform": {
      "theta": [
        0.35,
        0.35,
        0.35,
        0.35,
        0.35,
        0.35,
        0.35,
        0.35
      ],
      "news": 0
    },
    "heterogeneous": {
      "theta": [
        0.35,
        0.35,
        -0.6,
        -0.35,
        -0.1,
        0.15,
        0.5,
        0.8
      ],
      "news": 0
    },
    "shared_news": {
      "theta": [
        0.35,
        0.35,
        -0.6,
        -0.35,
        -0.1,
        0.15,
        0.5,
        0.8
      ],
      "news": 1
    }
  }
};
function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)|0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return(((t^(t>>>14))>>>0)+.5)/4294967296;};}

function near(a,b,t=1e-10){if(!Number.isFinite(a)||!Number.isFinite(b)||Math.abs(a-b)>t)throw Error("HOLD_NUMERIC "+a+" "+b);}

function req(a,msg){if(!a)throw Error(msg);}

function sum(a){return a.reduce((s,x)=>s+x,0);}

function shocks(c,seed,r){
 const rnd=rng((seed+Math.imul(r+1,0x9e3779b9))>>>0),n=c.n,sgn=rnd()<.5?-1:1;
 function normal(){return Math.sqrt(-2*Math.log(rnd()))*Math.cos(2*Math.PI*rnd());}
 const shared=new Float64Array(c.batches*n),local=new Float64Array(c.batches*2*n),u=new Float64Array(c.batches*2*c.batch),scale=Math.sqrt(1-c.rho*c.rho);
 const st=Array.from({length:n},normal),lt=Array.from({length:2*n},normal);
 for(let t=0;t<c.batches;t++){for(let i=0;i<n;i++){st[i]=c.rho*st[i]+scale*normal();shared[t*n+i]=st[i];}for(let i=0;i<2*n;i++){lt[i]=c.rho*lt[i]+scale*normal();local[t*2*n+i]=lt[i];}for(let i=0;i<2*c.batch;i++)u[t*2*c.batch+i]=rnd();}
 return {shared,local,u,sgn};
}

function prob(x){const m=Math.max(...x),a=x.map(v=>Math.exp(v-m)),s=sum(a);return a.map(v=>v/s);}

function sample(p,u){let s=0;for(let i=0;i<p.length-1;i++){s+=p[i];if(u<s)return i;}return p.length-1;}

function stats(a){const m=sum(a)/a.length,sd=Math.sqrt(sum(a.map(x=>(x-m)**2))/(a.length-1));return {mean:m,sd,mc95:[m-1.96*sd/Math.sqrt(a.length),m+1.96*sd/Math.sqrt(a.length)]};}

function quantile(a,p){const x=a.slice().sort((a,b)=>a-b),j=(x.length-1)*p,k=Math.floor(j);return x[k]+(j-k)*(x[Math.min(k+1,x.length-1)]-x[k]);}

function summarize(a){const x=a.filter(v=>v!==null);req(x.length>1,"HOLD_SUMMARY_SUPPORT");return {resolved:x.length,unresolved:a.length-x.length,...stats(x),q025_q975:[quantile(x,.025),quantile(x,.975)]};}

function rate(a){const n=a.length,k=a.filter(Boolean).length,p=k/n,z=1.96,d=1+z*z/n,m=(p+z*z/(2*n))/d,rad=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;return {n,k,fraction:p,wilson95:[Math.max(0,m-rad),Math.min(1,m+rad)]};}


function proj(a,mode){
 const A=a[0][0]-a[0][1],B=a[1][0]-a[1][1];return .5*(A+(mode==="common"?B:-B));
}
function start(c,sgn,mode,d=c.delta){
 const x=[Array(c.n).fill(c.initial),Array(c.n).fill(c.initial)];
 for(let g=0;g<2;g++){const k=sgn*(g===0||mode==="common"?1:-1);x[g][0]+=k*d;x[g][1]-=k*d;}return x;
}
function simulate(c,sh,context,L,w,mode,orientation,delta=c.delta,det=false){
 const a=L*(1-w),g=L*w,sgn=sh.sgn*orientation,x=start(c,sgn,mode,delta),flows=[Array(c.n).fill(0),Array(c.n).fill(0)],out=[];
 const T0=c.n*c.initial;
 for(let t=0;t<c.batches;t++){
  const pool=x[0].map((v,i)=>v+x[1][i]);
  const p=x.map(v=>prob(v.map((z,i)=>c.beta*context.theta[i]+context.news*sh.shared[t*c.n+i]+g*Math.log(pool[i])+a*Math.log(z))));
  for(let j=0;j<2;j++){
   const inc=Array(c.n).fill(0);
   if(det)for(let i=0;i<c.n;i++)inc[i]=c.batch*p[j][i];
   else for(let k=0;k<c.batch;k++)inc[sample(p[j],sh.u[t*2*c.batch+j*c.batch+k])]++;
   for(let i=0;i<c.n;i++){x[j][i]+=inc[i];flows[j][i]+=inc[i];}
   near(sum(x[j]),T0+(t+1)*c.batch,1e-8);
  }
  if(c.checkpoints.includes(t+1)){
   const N=(t+1)*c.batch,T=T0+N;
   const pool=x[0].map((v,i)=>(v+x[1][i])/(2*T));
   out.push({batch:t+1,stock:proj(x,mode)/T,flow:proj(flows,mode)/N,tv:sum(x[0].map((v,i)=>Math.abs(v-x[1][i])))/(2*T),pool_HHI:sum(pool.map(v=>v*v)),same_top:x[0].indexOf(Math.max(...x[0]))===x[1].indexOf(Math.max(...x[1]))?1:0});
  }
 }
 return {out,flows};
}
function tangent(c,sh,context,L,w){
 // Synchronous reference trajectory independent of omega at fixed total L.
 let x=Array(c.n).fill(c.initial),u=[1,-1,...Array(c.n-2).fill(0)],v=u.slice(),out=[];
 for(let t=0;t<c.batches;t++){
  const p=prob(x.map((z,i)=>c.beta*context.theta[i]+context.news*sh.shared[t*c.n+i]+L*Math.log(z)));
  function propagate(z,k){
   const r=z.map((a,i)=>a/x[i]),m=sum(p.map((a,i)=>a*r[i]));
   return z.map((a,i)=>a+c.batch*k*p[i]*(r[i]-m));
  }
  u=propagate(u,L);v=propagate(v,L*(1-w));near(sum(u),0,1e-7);near(sum(v),0,1e-7);
  x=x.map((a,i)=>a+c.batch*p[i]);const T=c.n*c.initial+(t+1)*c.batch;near(sum(x),T,1e-8);
  if(c.checkpoints.includes(t+1))out.push({batch:t+1,commonGain:(u[0]-u[1])*40/T,antiGain:(v[0]-v[1])*40/T,commonNorm:Math.sqrt(sum(u.map(a=>a*a)))/Math.sqrt(2)*80/T,antiNorm:Math.sqrt(sum(v.map(a=>a*a)))/Math.sqrt(2)*80/T});
 }
 return out;
}
function linear(c,k){let a=1,out=[];for(let t=0;t<c.batches;t++){a*=1+c.batch/(80+(t+1)*c.batch)*(k-1);if(c.checkpoints.includes(t+1))out.push(a);}return out;}
function pair(c,sh,context,L,w,mode,d=c.delta,det=false){
 const a=simulate(c,sh,context,L,w,mode,1,d,det),b=simulate(c,sh,context,L,w,mode,-1,d,det),D0=2*d/80;
 if(mode==="anti"&&w===1&&!det)req(JSON.stringify(a.flows)===JSON.stringify(b.flows),"HOLD_FULL_SHARING_SEED_INVARIANCE");
 return a.out.map((v,i)=>{const z=b.out[i],gain=sh.sgn*(v.stock-z.stock)/(2*D0),flow=sh.sgn*(v.flow-z.flow)/2;near(gain*D0,(80*D0+(v.batch*c.batch)*flow)/(80+v.batch*c.batch),1e-8);return {batch:v.batch,gain,flow,tv:(v.tv+z.tv)/2,pool_HHI:(v.pool_HHI+z.pool_HHI)/2,same_top:(v.same_top+z.same_top)/2};});
}
function tests2(c){
 const sh=shocks(c,c.seed,0);let max=0;
 for(const L of c.lambda)for(const w of c.omega){
  const a=tangent(c,sh,c.contexts.uniform,L,w),x=linear(c,L),y=linear(c,L*(1-w));
  for(let i=0;i<a.length;i++){near(a[i].commonGain,x[i],1e-8);near(a[i].antiGain,y[i],1e-8);near(a[i].commonNorm,Math.abs(x[i]),1e-8);near(a[i].antiNorm,Math.abs(y[i]),1e-8);}
 }
 for(const context of Object.values(c.contexts))for(const L of c.lambda)for(const w of [0,.5,1]){
  const r=tangent(c,sh,context,L,w);for(const mode of ["common","anti"]){
   const v=pair(c,sh,context,L,w,mode,1e-6,true);
   for(let i=0;i<v.length;i++){const y=r[i][mode==="common"?"commonGain":"antiGain"],err=Math.abs(v[i].gain-y)/Math.max(1,Math.abs(y));max=Math.max(max,err);near(err,0,2e-6);}
  }
 }
 return {uniform_mode_oracle:true,finite_difference_tangent:true,maximum_scaled_tangent_error:max,conservation_and_seed_flow_identity:true};
}
function run2(c,prior){
 const qa=tests2(c),rows=[],bridges=[];
 const bank=Array.from({length:c.reps},(_,r)=>shocks(c,c.seed,r));
 for(const [name,ctx] of Object.entries(c.contexts))for(const L of c.lambda)for(const w of c.omega){
  const tr=[],pairs={common:[],anti:[]};
  for(const sh of bank){
   tr.push(tangent(c,sh,ctx,L,w));
   for(const mode of ["common","anti"])pairs[mode].push(pair(c,sh,ctx,L,w,mode));
  }
  const checkpoints=c.checkpoints.map((t,i)=>{
   const v={batch:t,theory:Object.fromEntries(["commonGain","antiGain","commonNorm","antiNorm"].map(k=>[k,stats(tr.map(x=>x[i][k]))]))};
   for(const mode of ["common","anti"]){
    const p=pairs[mode].map(x=>x[i]);v[mode]=Object.fromEntries(["gain","flow","tv","pool_HHI","same_top"].map(k=>[k,stats(p.map(x=>x[k]))]));
   }
   return v;
  });
  rows.push({context:name,lambda:L,omega:w,alpha:L*(1-w),gamma:L*w,checkpoints});
 }
 // Independently replay PR132 endpoints in matching parameter settings.
 for(const [L,w] of [[1.5,0],[3,.5]]){
  const ref=prior.rows.find(x=>x.alpha===L*(1-w)&&x.gamma===L*w&&x.local_sigma===0);req(ref,"HOLD_PARENT_ROW");
  const a=Array.from({length:c.bridgeReps},(_,r)=>pair(c,shocks(c,c.seed,r),c.contexts.shared_news,L,w,"anti"));
  const v=c.checkpoints.map((t,i)=>{const flow=stats(a.map(x=>x[i].flow)),stock=stats(a.map(x=>x[i].gain*.1)),old=ref.checkpoints[i];for(const [p,q] of [[flow,old.randomized_flow_effect],[stock,old.randomized_stock_effect]]){near(p.mean,q.mean);near(p.sd,q.sd);p.mc95.forEach((z,j)=>near(z,q.mc95[j]));}return {batch:t,flow,stock};});
  bridges.push({lambda:L,omega:w,checkpoints:v});
 }
 // At omega=1 all antisymmetric seed effects on arrivals must vanish exactly;
 // common-only tangent at fixed L and exogenous path must not depend on omega.
 for(const name of Object.keys(c.contexts))for(const L of c.lambda){
  const z=rows.filter(x=>x.context===name&&x.lambda===L);const full=z.find(x=>x.omega===1);
  for(const q of full.checkpoints){near(q.anti.flow.mean,0);near(q.anti.gain.mean,80/(80+q.batch*c.batch));}
  for(const r of z)for(let i=0;i<c.checkpoints.length;i++)near(r.checkpoints[i].theory.commonGain.mean,z[0].checkpoints[i].theory.commonGain.mean,1e-8);
 }
 return {status:"SYNTHETIC_COUPLED_EVALUATION_MODES",config:c,qa:{...qa,full_sharing_anti_seed_null:true,common_reference_invariance:true,parent_PR132_endpoint_parity:true},bridges,rows,limits:["Synthetic same-menu two-group evaluation, fixed total feedback with varying allocation between local and pooled counts; not actual market data.","Uniform no-news critical conditions concern linear stability at symmetric uniform state, not globally attracting synchronization or a phase transition. Heterogeneous/shared-news tangent follows synchronous deterministic reference with no local noise.","Signed focal projection and full tangent Euclidean norm can differ. Stochastic finite perturbations and deterministic linear response are different estimands; raw between-group TV can remain positive because independent arrivals.","Common seed changes pooled initial composition; antisymmetric seed preserves it. Counterfactual changes initial count weights, not a real display experiment. Same shared shocks within paired worlds; conditional MC95 is simulation uncertainty only. No wagering or outcome inference."]};
}
function compact(r){return {qa:r.qa,bridges:r.bridges,rows:r.rows.map(x=>({context:x.context,lambda:x.lambda,omega:x.omega,checkpoints:x.checkpoints.map(q=>({batch:q.batch,theory:q.theory,common:q.common,anti:q.anti}))}))};}

const prior=JSON.parse(readFileSync(process.argv[3],"utf8"));const result=run2(cfg,prior);const orig=JSON.parse(readFileSync(process.argv[4],"utf8"));let n=0,max=0;function same(a,b){if(typeof a==="number"){near(a,b,1e-8*Math.max(1,Math.abs(a)));n++;max=Math.max(max,Math.abs(a-b));}else if(a!==null&&typeof a==="object"){req(b&&JSON.stringify(Object.keys(a))===JSON.stringify(Object.keys(b)),"HOLD_KEYS");for(const k of Object.keys(a))same(a[k],b[k]);}else req(a===b,"HOLD_VALUE");}same(orig,result);const out=process.argv[2]||"tmp/market-synchrony-modes.json";mkdirSync(dirname(out),{recursive:true});writeFileSync(out,JSON.stringify(result,null,2)+"\n");console.log(JSON.stringify({status:"SYNTHETIC_COUPLED_MODES_REPLAY",numeric_values:n,max_abs_diff:max,rows:result.rows.length,qa:result.qa}));
