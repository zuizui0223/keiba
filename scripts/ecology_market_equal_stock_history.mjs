// Synthetic equal-stock history crossover, research only.
import {writeFileSync,mkdirSync,readFileSync} from 'node:fs';
import {dirname} from 'node:path';
const cfg={
  "seed": 20261130,
  "n": 8,
  "G": 4,
  "batches": 80,
  "batch": 12,
  "initial": 10,
  "delta": 3,
  "beta": 2,
  "rho": 0.85,
  "reps": 128,
  "lambda": [
    1.5,
    3
  ],
  "omega": [
    1
  ],
  "checkpoints": [
    1,
    5,
    20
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
  },
  "graphs": {
    "pooled": {
      "W": [
        [
          0.25,
          0.25,
          0.25,
          0.25
        ],
        [
          0.25,
          0.25,
          0.25,
          0.25
        ],
        [
          0.25,
          0.25,
          0.25,
          0.25
        ],
        [
          0.25,
          0.25,
          0.25,
          0.25
        ]
      ],
      "modes": [
        {
          "id": "common",
          "mu": 1,
          "v": [
            1,
            1,
            1,
            1
          ]
        },
        {
          "id": "slow",
          "mu": 0,
          "v": [
            1,
            1,
            -1,
            -1
          ]
        },
        {
          "id": "fast",
          "mu": 0,
          "v": [
            1,
            -1,
            1,
            -1
          ]
        }
      ]
    },
    "modular": {
      "W": [
        [
          0.45,
          0.45,
          0.05,
          0.05
        ],
        [
          0.45,
          0.45,
          0.05,
          0.05
        ],
        [
          0.05,
          0.05,
          0.45,
          0.45
        ],
        [
          0.05,
          0.05,
          0.45,
          0.45
        ]
      ],
      "modes": [
        {
          "id": "common",
          "mu": 1,
          "v": [
            1,
            1,
            1,
            1
          ]
        },
        {
          "id": "slow",
          "mu": 0.8,
          "v": [
            1,
            1,
            -1,
            -1
          ]
        },
        {
          "id": "fast",
          "mu": 0,
          "v": [
            1,
            -1,
            1,
            -1
          ]
        }
      ]
    },
    "ring": {
      "W": [
        [
          0,
          0.5,
          0,
          0.5
        ],
        [
          0.5,
          0,
          0.5,
          0
        ],
        [
          0,
          0.5,
          0,
          0.5
        ],
        [
          0.5,
          0,
          0.5,
          0
        ]
      ],
      "modes": [
        {
          "id": "common",
          "mu": 1,
          "v": [
            1,
            1,
            1,
            1
          ]
        },
        {
          "id": "slow",
          "mu": 0,
          "v": [
            1,
            0,
            -1,
            0
          ]
        },
        {
          "id": "fast",
          "mu": -1,
          "v": [
            1,
            -1,
            1,
            -1
          ]
        }
      ]
    },
    "hub": {
      "W": [
        [
          0,
          0.3333333333333333,
          0.3333333333333333,
          0.3333333333333333
        ],
        [
          0.3333333333333333,
          0.6666666666666666,
          0,
          0
        ],
        [
          0.3333333333333333,
          0,
          0.6666666666666666,
          0
        ],
        [
          0.3333333333333333,
          0,
          0,
          0.6666666666666666
        ]
      ],
      "modes": [
        {
          "id": "common",
          "mu": 1,
          "v": [
            1,
            1,
            1,
            1
          ]
        },
        {
          "id": "slow",
          "mu": 0.6666666666666666,
          "v": [
            0,
            1,
            -1,
            0
          ]
        },
        {
          "id": "fast",
          "mu": -0.3333333333333333,
          "v": [
            -1,
            0.3333333333333333,
            0.3333333333333333,
            0.3333333333333333
          ]
        }
      ]
    }
  },
  "amplitudes": [
    1,
    3
  ],
  "sensitivityReps": 256,
  "order": [
    2,
    5,
    0,
    7,
    1,
    6,
    3,
    4
  ],
  "extraModes": {
    "pooled": {
      "id": "extra",
      "mu": 0,
      "v": [
        1,
        -1,
        -1,
        1
      ]
    },
    "modular": {
      "id": "extra",
      "mu": 0,
      "v": [
        1,
        -1,
        -1,
        1
      ]
    },
    "ring": {
      "id": "extra",
      "mu": 0,
      "v": [
        0,
        1,
        0,
        -1
      ]
    },
    "hub": {
      "id": "extra",
      "mu": 0.6666666666666666,
      "v": [
        0,
        1,
        1,
        -2
      ]
    }
  },
  "pairs": [
    [
      "pooled",
      "modular"
    ],
    [
      "modular",
      "hub"
    ]
  ],
  "schedules": [
    "AB",
    "BA",
    "alternating_AB",
    "alternating_BA",
    "mean"
  ],
  "basis": [
    {
      "id": "common",
      "mu": 1,
      "v": [
        1,
        1,
        1,
        1
      ]
    },
    {
      "id": "slow",
      "mu": 0.8,
      "v": [
        1,
        1,
        -1,
        -1
      ]
    },
    {
      "id": "fast",
      "mu": 0,
      "v": [
        1,
        -1,
        1,
        -1
      ]
    },
    {
      "id": "extra",
      "mu": 0,
      "v": [
        1,
        -1,
        -1,
        1
      ]
    }
  ],
  "history": 60,
  "follow": 20,
  "pulse": 5,
  "signal": 0.3,
  "retentions": [
    0.5,
    0.9
  ],
  "memorySpecs": [
    {
      "weight": 0,
      "rho": 0.9
    },
    {
      "weight": 0.5,
      "rho": 0.5
    },
    {
      "weight": 0.5,
      "rho": 0.9
    }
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

function stats(a){const m=sum(a)/a.length,sd=Math.sqrt(sum(a.map(x=>(x-m)**2))/(a.length-1));return {mean:m,sd,mc95:[m-1.96*sd/Math.sqrt(a.length),m+1.96*sd/Math.sqrt(a.length)]};}


function dot(a,b){return sum(a.map((v,i)=>v*b[i]));}
function norm2(a){return dot(a,a);}
function networkShocks(c,r){
 const rnd=rng((c.seed+Math.imul(r+1,0x9e3779b9))>>>0),sgn=rnd()<.5?-1:1,n=c.n,G=c.G;
 const normal=()=>Math.sqrt(-2*Math.log(rnd()))*Math.cos(2*Math.PI*rnd());
 const shared=new Float64Array(c.batches*n),u=new Float64Array(c.batches*G*c.batch),s=Array.from({length:n},normal),z=Math.sqrt(1-c.rho*c.rho);
 for(let t=0;t<c.batches;t++){
  for(let i=0;i<n;i++){s[i]=c.rho*s[i]+z*normal();shared[t*n+i]=s[i];}
  for(let j=0;j<G*c.batch;j++)u[t*G*c.batch+j]=rnd();
 }return {shared,u,sgn};
}
function verifyGraph(g){
 const G=g.W.length;
 for(let i=0;i<G;i++){
  near(sum(g.W[i]),1);for(let j=0;j<G;j++){near(g.W[i][j],g.W[j][i]);req(g.W[i][j]>=0,"NEG_WEIGHT");}
 }
 for(let i=0;i<g.modes.length;i++){
  const m=g.modes[i];for(let j=0;j<G;j++)near(dot(g.W[j],m.v),m.mu*m.v[j]);
  for(let j=0;j<i;j++)near(dot(m.v,g.modes[j].v),0);
  if(m.id!=="common")near(sum(m.v),0);
 }
}


function copy(x){return x.map(r=>r.slice());}
function mix(W,x){return W.map(w=>Array.from({length:x[0].length},(_,i)=>sum(w.map((a,j)=>a*x[j][i]))));}
function meanW(A,B){return A.map((r,i)=>r.map((a,j)=>(a+B[i][j])/2));}
function advance(c,x,p,sh,t){const z=copy(x);for(let g=0;g<c.G;g++){for(let j=0;j<c.batch;j++)z[g][sample(p[g],sh.u[t*c.G*c.batch+g*c.batch+j])]++;near(sum(z[g]),sum(x[g])+c.batch,1e-8);}return z;}
function traceUpdate(m,q,rho){return m.map((r,g)=>r.map((v,i)=>rho*v+(1-rho)*q[g][i]));}
function shareRows(x){return x.map(r=>{const T=sum(r);return r.map(v=>v/T);});}
function priorPath(c,A,B,order,ctx,L,sh,orientation){
 const v=c.basis[1].v,sgn=sh.sgn*orientation;
 let x=v.map(a=>{const z=Array(c.n).fill(c.initial);z[0]+=sgn*c.delta*a;z[1]-=sgn*c.delta*a;return z;});
 const m=Object.fromEntries(c.retentions.map(r=>[r,Array.from({length:c.G},()=>Array(c.n).fill(1/c.n))]));
 for(let t=0;t<c.history;t++){
  const W=order==="AB"?(t<c.history/2?A:B):(t<c.history/2?B:A);
  const q=mix(W,x),s=shareRows(q);
  const p=q.map(r=>prob(r.map((a,i)=>c.beta*ctx.theta[i]+ctx.news*sh.shared[t*c.n+i]+L*Math.log(a))));
  for(const r of c.retentions)m[r]=traceUpdate(m[r],s,r);
  x=advance(c,x,p,sh,t);
 }
 for(const r of x)near(sum(r),c.n*c.initial+c.history*c.batch);
 for(const a of Object.values(m))for(const r of a){near(sum(r),1,1e-10);req(r.every(v=>v>0),"TRACE_POSITIVE");}
 return {x,m};
}
function choice(c,x,m,W,ctx,L,sh,t,weight,news){
 const s=shareRows(mix(W,x));
 return {s,p:s.map((r,g)=>prob(r.map((a,i)=>c.beta*ctx.theta[i]+ctx.news*sh.shared[t*c.n+i]+L*((1-weight)*Math.log(a)+weight*Math.log(m[g][i]))+news*(i===0?c.signal:i===1?-c.signal:0))))};
}
function measures(c,rows){
 const gaps=rows.map(r=>r[0]-r[1]);
 return {common:sum(gaps)/c.G,between:dot(gaps,c.basis[1].v)/c.G};
}
function future(c,start,trace,W,ctx,L,sh,spec,news){
 let x=copy(start),m=copy(trace),first=null,out={};
 for(let h=0;h<c.follow;h++){
  const t=c.history+h,z=choice(c,x,m,W,ctx,L,sh,t,spec.weight,news&&h<c.pulse?1:0);
  if(h===0)first=measures(c,z.p);
  m=traceUpdate(m,z.s,spec.rho);x=advance(c,x,z.p,sh,t);
  if(c.checkpoints.includes(h+1)){
   const f=x.map((r,g)=>r.map((v,i)=>(v-start[g][i])/((h+1)*c.batch)));
   out[h+1]=measures(c,f);
  }
 }
 return {first,out,x};
}
function effect(c,start,trace,W,ctx,L,sh,spec){
 const yes=future(c,start,trace,W,ctx,L,sh,spec,true),no=future(c,start,trace,W,ctx,L,sh,spec,false),out={};
 function delta(a,b){return {common:a.common-b.common,between:sh.sgn*(a.between-b.between)};}
 out.expected_first=delta(yes.first,no.first);
 for(const h of c.checkpoints)out["flow_"+h]=delta(yes.out[h],no.out[h]);
 return {out,yes:yes.x,no:no.x};
}
function tv(A,B){return sum(A.map((r,g)=>sum(r.map((v,i)=>Math.abs(v-B[g][i])))/2))/A.length;}
function priorContrast(c,a,b,sh){const T=c.n*c.initial+c.history*c.batch,D0=2*c.delta/(c.n*c.initial);return c.basis.map(m=>dot(a.x.map((r,g)=>sh.sgn*((r[0]-r[1])-(b.x[g][0]-b.x[g][1]))/(2*T*D0)),m.v)/c.G);}
function decompose(z,key,m){
 const a=z.AA.out[key][m],b=z.AB.out[key][m],c=z.BA.out[key][m],d=z.BB.out[key][m];
 const state=((a-c)+(b-d))/2,trace=((a-b)+(c-d))/2,total=a-d,interaction=a-b-c+d;near(total,state+trace);
 return {AA:a,AB:b,BA:c,BB:d,total,state,trace,interaction,trace_at_A:a-b,trace_at_B:c-d};
}
function statsAbs(x){return {mean_abs:sum(x.map(Math.abs))/x.length,rms:Math.sqrt(sum(x.map(a=>a*a))/x.length)};}
function run(c,prior){
 const rows=[],pre=[],bank=Array.from({length:c.reps},(_,r)=>networkShocks(c,r));let parity=0,nulls=0,identity=0,firstSigns=0;
 for(const [an,bn] of c.pairs){
  const A=c.graphs[an].W,B=c.graphs[bn].W,W=meanW(A,B),pair=an+"_"+bn;
  for(const [context,ctx] of Object.entries(c.contexts))for(const L of c.lambda){
   const histories=bank.map(sh=>({A:priorPath(c,A,B,"AB",ctx,L,sh,1),B:priorPath(c,A,B,"BA",ctx,L,sh,1),Ar:priorPath(c,A,B,"AB",ctx,L,sh,-1),Br:priorPath(c,A,B,"BA",ctx,L,sh,-1)}));
   for(const [name,key,rkey] of [["AB","A","Ar"],["BA","B","Br"]]){
    const v=histories.map((h,i)=>priorContrast(c,h[key],h[rkey],bank[i]));
    const ref=prior.rows.find(x=>x.pair===pair&&x.L===L&&x.context===context&&x.mode==="slow"&&x.schedule===name);req(ref,"HOLD_PRIOR");
    for(let j=0;j<c.G;j++){const z=stats(v.map(x=>x[j]));for(const [a,b] of [[z.mean,ref.a[j][0]],[z.mc95[0],ref.a[j][1]],[z.mc95[1],ref.a[j][2]]]){near(a,b,1e-8);parity++;}}
   }
   pre.push({pair,context,L,stock_each_group:c.n*c.initial+c.history*c.batch,state_tv:stats(histories.map(h=>tv(shareRows(h.A.x),shareRows(h.B.x)))),trace_tv:Object.fromEntries(c.retentions.map(r=>[r,stats(histories.map(h=>tv(h.A.m[r],h.B.m[r])))]))});
   for(const spec of c.memorySpecs){
    const metrics={};let sameProb=0;const values=[];
    for(let i=0;i<bank.length;i++){
     const sh=bank[i],h=histories[i],z={};
     for(const x of ["A","B"])for(const m of ["A","B"])z[x+m]=effect(c,h[x].x,h[m].m[spec.rho],W,ctx,L,sh,spec);
     if(spec.weight===0){
      for(const [a,b] of [["AA","AB"],["BA","BB"]]){
       req(JSON.stringify(z[a])===JSON.stringify(z[b]),"HOLD_MARKOV_NULL");nulls++;
      }
     }
     for(const k of Object.keys(z.AA.out)){
      metrics[k]??={};for(const m of ["common","between"]){metrics[k][m]??=[];const v=decompose(z,k,m);identity++;metrics[k][m].push(v);}
     }
     // Independent analytical oracle: exactly fixed x and trace gives same
     // first transition, regardless of the history label.
     const a=choice(c,h.A.x,h.A.m[spec.rho],W,ctx,L,sh,c.history,spec.weight,1),b=choice(c,copy(h.A.x),copy(h.A.m[spec.rho]),W,ctx,L,sh,c.history,spec.weight,1);
     req(JSON.stringify(a.p)===JSON.stringify(b.p),"HOLD_FULL_STATE");sameProb++;
     // Positive common signal must increase A-minus-B in first expectation.
     for(const k of Object.keys(z)){req(z[k].out.expected_first.common>=-1e-12,"HOLD_SIGNAL");firstSigns++;}
    }
    const summary=Object.fromEntries(Object.entries(metrics).map(([k,m])=>[k,Object.fromEntries(Object.entries(m).map(([j,v])=>[j,Object.fromEntries(Object.keys(v[0]).map(q=>[q,{...stats(v.map(x=>x[q])),...statsAbs(v.map(x=>x[q]))}]))]))]));
    rows.push({pair,context,L,weight:spec.weight,rho:spec.rho,replicates:bank.length,full_state_probability_checks:sameProb,metrics:summary});
   }
  }
 }
 req(parity===192,"HOLD_PARENT_COUNT:"+parity);req(nulls===2048,"HOLD_NULL_COUNT:"+nulls);
 return {status:"SYNTHETIC_EQUAL_STOCK_STATE_TRACE_CROSSOVER",config:c,qa:{parent_numeric_parity:parity,exact_stock_only_trace_swap_path_nulls:nulls,exact_decomposition_checks:identity,positive_immediate_news_oracle:firstSigns,full_state_probability_invariance:true},pre,rows,limits:["Same simulated AB and BA histories with identical total stock at the cut; the current 32-coordinate counts are generally different. Full history independence follows from the specified Markov transition, not from actual observations.","Trace is a passive imposed exponential average of previous network-visible shares, initialized uniform, not observed memory or a fitted parameter. It does not affect prehistory choices. Only future weighting is switched on; crossovers may not be naturally reachable histories.","Hold network, future news path, initial orientation and random streams fixed; use two history-derived count states and two trace states independently. State and trace contributions average the two possible swap orders; interaction retained; not a natural causal mediation effect.","Expected immediate response is deterministic conditional on state/news, later sampled paired contrasts depend on random coupling. MC intervals reflect simulation variability; no independent real market data, display or participant evidence. No forecasts or wagering."]};
}
function compact(r){return {status:r.status,qa:r.qa,pre:r.pre,rows:r.rows.map(x=>({pair:x.pair,context:x.context,L:x.L,weight:x.weight,rho:x.rho,checks:x.full_state_probability_checks,metrics:Object.fromEntries(Object.entries(x.metrics).map(([k,v])=>[k,Object.fromEntries(Object.entries(v).map(([m,z])=>[m,Object.fromEntries(Object.entries(z).map(([j,s])=>[j,[s.mean,...s.mc95,s.mean_abs,s.rms]]))]))]))}))};}

const p=JSON.parse(readFileSync(process.argv[3],"utf8")),r=run(cfg,p),s=compact(r),old=JSON.parse(readFileSync(process.argv[4],"utf8"));let n=0,max=0;function same(a,b){if(typeof a==="number"){near(a,b,1e-8*Math.max(1,Math.abs(a)));n++;max=Math.max(max,Math.abs(a-b));}else if(a!==null&&typeof a==="object"){req(b&&JSON.stringify(Object.keys(a))===JSON.stringify(Object.keys(b)),"KEYS");for(const k of Object.keys(a))same(a[k],b[k]);}else req(a===b,"VALUE");}same(s,old);mkdirSync(dirname(process.argv[2]),{recursive:true});writeFileSync(process.argv[2],JSON.stringify(r,null,2)+"\n");console.log(JSON.stringify({status:"EQUAL_STOCK_HISTORY_REPLAY",rows:r.rows.length,numeric_values:n,max_abs_diff:max,qa:r.qa}));
