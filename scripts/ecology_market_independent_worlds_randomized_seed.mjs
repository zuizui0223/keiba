// Research only: independent synthetic evaluation worlds, no prices or wagering.
import {writeFileSync,mkdirSync,readFileSync} from 'node:fs';
import {dirname} from 'node:path';
const cfg={
  "seed": 20261129,
  "calibrationSeed": 20261204,
  "n": 8,
  "batches": 60,
  "batch": 12,
  "initial": 10,
  "delta": 4,
  "beta": 2,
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
  "rho": 0.85,
  "sharedNews": 1,
  "localNews": [
    0,
    0.8
  ],
  "alpha": [
    -1,
    0,
    0.5,
    1.5
  ],
  "gamma": [
    0,
    1.5
  ],
  "reps": 256,
  "calibrationReps": 512,
  "checkpoints": [
    10,
    30,
    60
  ]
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

function score(y1,y2,x){
 const B=sum(y1),C=sum(y2),N=B+C,p=y1.map((v,i)=>(v+y2[i])/N),m=sum(p.map((v,i)=>v*x[i]));
 const U=sum(y1.map((v,i)=>(v-B*p[i])*x[i]));
 const V=B*C/(N-1)*sum(p.map((v,i)=>v*(x[i]-m)**2));
 req(V>=0,"HOLD_VARIANCE");return {U,V};
}

function sim(c,sh,alpha,gamma,sigma,orientation){
 const n=c.n,stock=[Array(n).fill(c.initial),Array(n).fill(c.initial)],sgn=orientation*sh.sgn;
 stock[0][0]+=sgn*c.delta;stock[0][1]-=sgn*c.delta;stock[1][0]-=sgn*c.delta;stock[1][1]+=sgn*c.delta;
 let U=0,V=0,postU=0,postV=0,flows=[Array(n).fill(0),Array(n).fill(0)],paths=[],maxLogOddsError=0,first=0;
 for(let t=0;t<c.batches;t++){
  const pool=stock[0].map((v,i)=>v+stock[1][i]),x=stock[0].map((v,i)=>Math.log(v)-Math.log(stock[1][i]));
  const logits=[0,1].map(g=>stock[g].map((v,i)=>c.beta*c.theta[i]+c.sharedNews*sh.shared[t*n+i]+gamma*Math.log(pool[i])+alpha*Math.log(v)+sigma*sh.local[t*2*n+g*n+i]));
  const p=logits.map(prob);
  for(let i=1;i<n;i++){const contrast=(Math.log(p[0][i]/p[0][0])-Math.log(p[1][i]/p[1][0]));const target=alpha*(x[i]-x[0])+sigma*(sh.local[t*2*n+i]-sh.local[t*2*n]-sh.local[t*2*n+n+i]+sh.local[t*2*n+n]);maxLogOddsError=Math.max(maxLogOddsError,Math.abs(contrast-target));near(contrast,target);}
  const y=[Array(n).fill(0),Array(n).fill(0)];
  for(let g=0;g<2;g++)for(let j=0;j<c.batch;j++)y[g][sample(p[g],sh.u[t*2*c.batch+g*c.batch+j])]++;
  const z=score(y[0],y[1],x);U+=z.U;V+=z.V;if(t>=10){postU+=z.U;postV+=z.V;}
  for(let g=0;g<2;g++){for(let i=0;i<n;i++){stock[g][i]+=y[g][i];flows[g][i]+=y[g][i];}near(sum(stock[g]),n*c.initial+(t+1)*c.batch);near(sum(flows[g]),(t+1)*c.batch);}
  if(t===0)first=((y[0][0]-y[0][1])-(y[1][0]-y[1][1]))/(2*c.batch);
  if(c.checkpoints.includes(t+1)){const N=(t+1)*c.batch;
   paths.push({batch:t+1,flowContrast:((flows[0][0]-flows[0][1])-(flows[1][0]-flows[1][1]))/(2*N),stockContrast:((stock[0][0]-stock[0][1])-(stock[1][0]-stock[1][1]))/(2*(n*c.initial+N)),stockTV:sum(stock[0].map((v,i)=>Math.abs(v-stock[1][i])))/(2*(n*c.initial+N))});
  }
 }
 if(V<=1e-12)near(U,0);if(postV<=1e-12)near(postU,0);
 return {Z:V>1e-12?U/Math.sqrt(V):null,postZ:postV>1e-12?postU/Math.sqrt(postV):null,U,V,first,paths,maxLogOddsError,finalFlow:flows};
}

function stats(a){const m=sum(a)/a.length,sd=Math.sqrt(sum(a.map(x=>(x-m)**2))/(a.length-1));return {mean:m,sd,mc95:[m-1.96*sd/Math.sqrt(a.length),m+1.96*sd/Math.sqrt(a.length)]};}

function quantile(a,p){const x=a.slice().sort((a,b)=>a-b),j=(x.length-1)*p,k=Math.floor(j);return x[k]+(j-k)*(x[Math.min(k+1,x.length-1)]-x[k]);}

function summarize(a){const x=a.filter(v=>v!==null);req(x.length>1,"HOLD_SUMMARY_SUPPORT");return {resolved:x.length,unresolved:a.length-x.length,...stats(x),q025_q975:[quantile(x,.025),quantile(x,.975)]};}

function rate(a){const n=a.length,k=a.filter(Boolean).length,p=k/n,z=1.96,d=1+z*z/n,m=(p+z*z/(2*n))/d,rad=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;return {n,k,fraction:p,wilson95:[Math.max(0,m-rad),Math.min(1,m+rad)]};}

function tests(c){
 const labels=[0,0,1,2],x=[-.5,.3,1.2],zs=[];let expected;
 for(let i=0;i<4;i++)for(let j=i+1;j<4;j++){const a=[0,0,0];a[labels[i]]++;a[labels[j]]++;const b=[2,1,1].map((v,k)=>v-a[k]);const z=score(a,b,x);zs.push(z.U);expected=z.V;}
 near(sum(zs)/zs.length,0);near(sum(zs.map(v=>v*v))/zs.length,expected);
 const z=score([0,12,0],[0,12,0],x);near(z.U,0);near(z.V,0);
 const sh=shocks(c,c.seed,0);
 for(const gamma of c.gamma)for(const sigma of c.localNews){const a=sim(c,sh,0,gamma,sigma,1),b=sim(c,sh,0,gamma,sigma,-1);req(JSON.stringify(a.finalFlow)===JSON.stringify(b.finalFlow),"HOLD_ZERO_SEED");near(a.first,b.first);for(let i=0;i<a.paths.length;i++)near(a.paths[i].flowContrast,b.paths[i].flowContrast);}
 const a=sim(c,sh,1.5,1.5,.8,1),b=sim(c,shocks(c,c.seed,0),1.5,1.5,.8,1);req(JSON.stringify(a)===JSON.stringify(b),"HOLD_REPRO");
 return {hypergeometric_oracle:true,zero_variance_oracle:true,exact_no_local_feedback_seed_invariance:true,conservation:true,common_utility_logratio_cancellation:true,deterministic_reproduction:true};
}

function run(c){
 const qa=tests(c),cal=[],rows=[];let maxLogOddsError=0;
 for(const gamma of c.gamma){
  const v=[];for(let r=0;r<c.calibrationReps;r++){const a=sim(c,shocks(c,c.calibrationSeed,r),0,gamma,0,1);v.push(a);maxLogOddsError=Math.max(maxLogOddsError,a.maxLogOddsError);}
  cal.push({gamma,reps:c.calibrationReps,Z:summarize(v.map(x=>x.Z)),postZ:summarize(v.map(x=>x.postZ))});
 }
 const seedBank=Array.from({length:c.reps},(_,r)=>shocks(c,c.seed,r));
 for(const gamma of c.gamma)for(const sigma of c.localNews)for(const alpha of c.alpha){
  const aa=[],d=[];const k=cal.find(x=>x.gamma===gamma);
  for(const sh of seedBank){const a=sim(c,sh,alpha,gamma,sigma,1),b=sim(c,sh,alpha,gamma,sigma,-1);aa.push(a);maxLogOddsError=Math.max(maxLogOddsError,a.maxLogOddsError,b.maxLogOddsError);
   if(alpha===0)req(JSON.stringify(a.finalFlow)===JSON.stringify(b.finalFlow),"HOLD_NULL_SEED");
   d.push({first:sh.sgn*(a.first-b.first)/2,paths:a.paths.map((v,i)=>({batch:v.batch,flowEffect:sh.sgn*(v.flowContrast-b.paths[i].flowContrast)/2,stockEffect:sh.sgn*(v.stockContrast-b.paths[i].stockContrast)/2}))});
  }
  rows.push({alpha,gamma,local_sigma:sigma,replicates:c.reps,score:summarize(aa.map(x=>x.Z)),post_score:summarize(aa.map(x=>x.postZ)),
   positive_score:rate(aa.map(x=>x.Z!==null&&x.Z>k.Z.q025_q975[1])),negative_score:rate(aa.map(x=>x.Z!==null&&x.Z<k.Z.q025_q975[0])),
   positive_post_score:rate(aa.map(x=>x.postZ!==null&&x.postZ>k.postZ.q025_q975[1])),negative_post_score:rate(aa.map(x=>x.postZ!==null&&x.postZ<k.postZ.q025_q975[0])),
   first_batch_randomized_flow_effect:stats(d.map(x=>x.first)),checkpoints:c.checkpoints.map((t,i)=>({batch:t,randomized_flow_effect:stats(d.map(x=>x.paths[i].flowEffect)),randomized_stock_effect:stats(d.map(x=>x.paths[i].stockEffect)),ordinary_between_group_TV:stats(aa.map(x=>x.paths[i].stockTV))}))});
 }
 return {status:"SYNTHETIC_SHARED_NEWS_LOCAL_FEEDBACK_IDENTIFICATION",config:c,qa:{...qa,max_logratio_identity_error:maxLogOddsError},calibration:cal,rows,limits:["Artificial matched choice menus, two groups, shared latent evidence/news and pooled-popularity feedback; independent group-specific AR1 news and sampling shocks. No actual market or participant records.","Conditional score null cancels identical shared logits by conditioning on pooled per-item arrivals and equal group size. It does not cancel group-specific news, preferences, opportunity or measurement. Empirical quantiles calibrated on independent synthetic replicates for each gamma; not a real-data p-value. Zero conditional variance is unresolved, calibration quantiles use resolved runs, rejection frequencies retain all runs as denominator.","Seed intervention changes artificial starting counts, not a verified display-only randomized field experiment. Same shocks in seed-swap paired worlds; new-arrival effects exclude seed counts. No empirical causal effect.","One synthetic heterogeneous field and fixed parameter grid. Conditional MC intervals and Wilson intervals describe simulation error only. No real horse, price, outcome or wagering inference."]};
}
const result=run(cfg);const original=JSON.parse(readFileSync(process.argv[3],"utf8"));let n=0,max=0;function same(a,b){if(typeof a==="number"){near(a,b,1e-9*Math.max(1,Math.abs(a)));max=Math.max(max,Math.abs(a-b));n++;}else if(a!==null&&typeof a==="object"){req(b&&JSON.stringify(Object.keys(a))===JSON.stringify(Object.keys(b)),"HOLD_KEYS");for(const k of Object.keys(a))same(a[k],b[k]);}else req(a===b,"HOLD_VALUE");}same(original,result);const out=process.argv[2]||"tmp/market-independent-worlds.json";mkdirSync(dirname(out),{recursive:true});writeFileSync(out,JSON.stringify(result,null,2)+"\n");console.log(JSON.stringify({status:"SYNTHETIC_SHARED_NEWS_REPLAY",numeric_values:n,max_abs_diff:max,rows:result.rows.length,qa:result.qa}));
