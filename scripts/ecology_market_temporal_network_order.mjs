// Research-only temporal network ordering.
import {writeFileSync,mkdirSync,readFileSync} from 'node:fs';
import {dirname} from 'node:path';
const cfg={
  "seed": 20261130,
  "n": 8,
  "G": 4,
  "batches": 60,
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

function matMul(A,B){return A.map(a=>B[0].map((_,j)=>sum(a.map((x,k)=>x*B[k][j]))));}
function matVec(A,v){return A.map(a=>dot(a,v));}
function frob(A){return Math.sqrt(sum(A.map(norm2)));}
function diff(A,B){return A.map((r,i)=>r.map((v,j)=>v-B[i][j]));}
function eye(G){return Array.from({length:G},(_,i)=>Array.from({length:G},(_,j)=>i===j?1:0));}
function schedule(c,A,B,s){
 const mean=A.map((r,i)=>r.map((v,j)=>(v+B[i][j])/2));
 return Array.from({length:c.batches},(_,t)=>s==="mean"?mean:s==="AB"?(t<c.batches/2?A:B):s==="BA"?(t<c.batches/2?B:A):s==="alternating_AB"?(t%2===0?A:B):(t%2===0?B:A));
}
function matrixPath(c,Ws,L,constant=false){
 let M=eye(c.G);const T0=c.n*c.initial,eta0=c.batch/(T0+(c.batches/2+1)*c.batch);let out=[];
 for(let t=0;t<Ws.length;t++){
  const eta=constant?eta0:c.batch/(T0+(t+1)*c.batch);
  M=matMul(Ws[t].map((r,i)=>r.map((v,j)=>eta*L*v+(i===j?1-eta:0))),M);
  if(c.checkpoints.includes(t+1))out.push(M);
 }
 return out;
}
function tangentTime(c,Ws,ctx,L,sh,v){
 let x=Array(c.n).fill(c.initial),z=v.map(a=>[a,-a,...Array(c.n-2).fill(0)]),out=[];
 for(let t=0;t<c.batches;t++){
  const p=prob(x.map((a,i)=>c.beta*ctx.theta[i]+ctx.news*sh.shared[t*c.n+i]+L*Math.log(a)));
  const mix=Ws[t].map(w=>Array.from({length:c.n},(_,i)=>sum(w.map((a,j)=>a*z[j][i]))));
  z=z.map((r,g)=>{const q=mix[g].map((v,i)=>v/x[i]),m=dot(p,q);return r.map((a,i)=>a+c.batch*L*p[i]*(q[i]-m));});
  for(const r of z)near(sum(r),0,1e-7);
  x=x.map((a,i)=>a+c.batch*p[i]);
  if(c.checkpoints.includes(t+1)){const T=c.n*c.initial+(t+1)*c.batch;out.push(z.map(r=>(r[0]-r[1])*c.n*c.initial/(2*T)));}
 }
 return out;
}
function simTime(c,Ws,ctx,L,sh,v,d,orientation,det){
 const G=c.G,n=c.n,B=c.batch,T0=c.n*c.initial,sgn=sh.sgn*orientation;
 const x=v.map(a=>{const z=Array(n).fill(c.initial);z[0]+=sgn*d*a;z[1]-=sgn*d*a;return z;});
 const out=[];
 for(let t=0;t<c.batches;t++){
  const mix=Ws[t].map(w=>Array.from({length:n},(_,i)=>sum(w.map((a,j)=>a*x[j][i]))));
  const p=mix.map(r=>prob(r.map((a,i)=>c.beta*ctx.theta[i]+ctx.news*sh.shared[t*n+i]+L*Math.log(a))));
  for(let j=0;j<G;j++){
   const y=Array(n).fill(0);
   if(det)for(let i=0;i<n;i++)y[i]=B*p[j][i];
   else for(let k=0;k<B;k++)y[sample(p[j],sh.u[t*G*B+j*B+k])]++;
   for(let i=0;i<n;i++)x[j][i]+=y[i];
   near(sum(x[j]),T0+(t+1)*B,1e-8);
  }
  if(c.checkpoints.includes(t+1)){
   const T=T0+(t+1)*B,stock=x.map(r=>(r[0]-r[1])/T),pool=Array.from({length:n},(_,i)=>sum(x.map(r=>r[i]))/(G*T));let tv=0;
   for(let i=0;i<G;i++)for(let j=i+1;j<G;j++)tv+=sum(x[i].map((a,k)=>Math.abs(a-x[j][k])))/(2*T);
   out.push({stock,tv:tv/(G*(G-1)/2),hhi:norm2(pool)});
  }
 }
 return out;
}
function project(c,s){return c.basis.map(m=>dot(m.v,s)/c.G);}
function pairedTime(c,Ws,ctx,L,sh,v,d,det){
 const a=simTime(c,Ws,ctx,L,sh,v,d,1,det),b=simTime(c,Ws,ctx,L,sh,v,d,-1,det),D0=2*d/(c.n*c.initial);
 return a.map((r,i)=>{const s=r.stock.map((x,j)=>sh.sgn*(x-b[i].stock[j])/(2*D0)),co=project(c,s);near(norm2(co),norm2(s)/c.G,1e-8);return {co,tv:(r.tv+b[i].tv)/2,hhi:(r.hhi+b[i].hhi)/2};});
}
function classify(a){return a.mc95[0]>0?"positive":a.mc95[1]<0?"negative":"unresolved";}
function summary(a,idx){
 const co=cDummy(a);function cDummy(a){return Array.from({length:a[0].co.length},(_,j)=>stats(a.map(x=>x.co[j])));}
 return {co,off:stats(a.map(x=>Math.sqrt(norm2(x.co.filter((_,j)=>j!==idx))))),differential:stats(a.map(x=>Math.sqrt(norm2(x.co.slice(1))))),tv:stats(a.map(x=>x.tv)),hhi:stats(a.map(x=>x.hhi))};
}
function tests(c){
 const sh=networkShocks(c,0);let max=0,uniform=0,fd=0;
 for(const names of c.pairs){
  const A=c.graphs[names[0]].W,B=c.graphs[names[1]].W;
  for(const L of c.lambda)for(const sch of c.schedules){
   const Ws=schedule(c,A,B,sch);
   for(let i=0;i<c.G;i++)for(let j=0;j<c.G;j++)near(sum(Ws.map(W=>W[i][j]))/Ws.length,(A[i][j]+B[i][j])/2,1e-10);
   for(const m of c.basis){
    const q=tangentTime(c,Ws,c.contexts.uniform,L,sh,m.v),mat=matrixPath(c,Ws,L);
    for(let t=0;t<q.length;t++)for(let j=0;j<c.G;j++){const v=matVec(mat[t],m.v)[j],err=Math.abs(q[t][j]-v)/Math.max(1,Math.abs(v));near(err,0,1e-8);uniform++;}
    for(const ctx of Object.values(c.contexts)){
     const v=pairedTime(c,Ws,ctx,L,sh,m.v,1e-5,true),r=tangentTime(c,Ws,ctx,L,sh,m.v);
     for(let t=0;t<v.length;t++)for(let j=0;j<c.G;j++){const a=project(c,r[t])[j],err=Math.abs(v[t].co[j]-a)/Math.max(1,Math.abs(a));max=Math.max(max,err);near(err,0,2e-6);fd++;}
    }
   }
  }
 }
 return {same_integrated_network:true,orthogonal_projection:true,uniform_matrix_checks:uniform,finite_difference_checks:fd,max_scaled_fd_error:max};
}
function run(c,prior){
 for(const m of c.basis)near(norm2(m.v),c.G);
 for(let i=0;i<c.G;i++)for(let j=0;j<c.G;j++)near(dot(c.basis[i].v,c.basis[j].v),i===j?c.G:0);
 const qa=tests(c),rows=[],contrasts=[],linear=[],bank=Array.from({length:c.reps},(_,r)=>networkShocks(c,r));let bridge=0;
 // Matched constant modular bridge (same original RNG, d3, first 64).
 const W=c.graphs.modular.W,Ws=Array.from({length:c.batches},()=>W);
 for(const [context,ctx] of Object.entries(c.contexts))for(const L of c.lambda)for(const [idx,m] of c.basis.entries()){
  const z=summary(bank.slice(0,64).map(sh=>pairedTime(c,Ws,ctx,L,sh,m.v,c.delta,false).at(-1)),idx),p=prior.rows.find(x=>x.context===context&&x.graph==="modular"&&x.L===L&&x.d===3&&x.mode===m.id);req(p,"HOLD_PARENT");
  for(let j=0;j<c.G;j++){near(z.co[j].mean,p.coeff[j][0]);near(z.co[j].mc95[0],p.coeff[j][1]);near(z.co[j].mc95[1],p.coeff[j][2]);bridge+=3;}
  near(z.off.mean,p.off);bridge++;
 }
 for(const names of c.pairs){
  const A=c.graphs[names[0]].W,B=c.graphs[names[1]].W,pair=names.join("_"),comm=frob(diff(matMul(A,B),matMul(B,A)));
  for(const L of c.lambda){
   const mats=Object.fromEntries(c.schedules.map(s=>[s,schedule(c,A,B,s)]));
   const actual=Object.fromEntries(c.schedules.map(s=>[s,matrixPath(c,mats[s],L).at(-1)])),fixed=Object.fromEntries(c.schedules.map(s=>[s,matrixPath(c,mats[s],L,true).at(-1)]));
   const matDiff=(o,a,b)=>frob(diff(o[a],o[b]));
   const q={pair,L,commutator_frob:comm,dynamic_block_difference:matDiff(actual,"AB","BA"),fixed_eta_block_difference:matDiff(fixed,"AB","BA"),dynamic_alternating_difference:matDiff(actual,"alternating_AB","alternating_BA"),fixed_eta_alternating_difference:matDiff(fixed,"alternating_AB","alternating_BA")};
   if(comm<1e-10)near(q.fixed_eta_block_difference,0,1e-8);linear.push(q);
   for(const [context,ctx] of Object.entries(c.contexts))for(const [idx,m] of c.basis.entries()){
    const all={};
    for(const s of c.schedules){
     const W=mats[s],r=bank.map(sh=>tangentTime(c,W,ctx,L,sh,m.v).map(v=>project(c,v))),a=bank.map(sh=>pairedTime(c,W,ctx,L,sh,m.v,c.delta,false)),d=bank.map(sh=>pairedTime(c,W,ctx,L,sh,m.v,c.delta,true));all[s]={r,a,d};
     const checkpoints=c.checkpoints.map((t,i)=>({batch:t,local:Array.from({length:c.G},(_,j)=>stats(r.map(x=>x[i][j]))),stochastic:summary(a.map(x=>x[i]),idx),deterministic:summary(d.map(x=>x[i]),idx)}));
     rows.push({pair,L,context,mode:m.id,schedule:s,checkpoints});
    }
    for(const [s1,s2] of [["AB","BA"],["alternating_AB","alternating_BA"],["AB","mean"],["BA","mean"]]){
     const p=all[s1],q=all[s2];
     const checkpoints=c.checkpoints.map((t,i)=>{const z={batch:t};for(const k of ["a","d","r"]){const d=p[k].map((x,j)=>{const a=k==="r"?x[i]:x[i].co,b=k==="r"?q[k][j][i]:q[k][j][i].co;return a.map((v,j)=>v-b[j]);});const st=d[0].map((_,j)=>stats(d.map(x=>x[j])));z[k]={co:st,mode_difference_norm:stats(d.map(x=>Math.sqrt(norm2(x)))),target_class:classify(st[idx])};}return z;});
     contrasts.push({pair,L,context,mode:m.id,first:s1,second:s2,checkpoints});
    }
   }
  }
 }
 req(bridge===208,"HOLD_BRIDGE:"+bridge);
 return {status:"SYNTHETIC_TEMPORAL_NETWORK_ORDER",config:c,qa:{...qa,parent_numeric_parity:bridge},linear,rows,contrasts,limits:["Artificial equal sized groups and same menus; fixed full network feedback, no local external shocks. The same integrated weighted matrices are compared, not empirically observed information sharing.","Constant eta is a diagnostic linear counterfactual only, chosen at midpoint, not a valid accumulated-stock process. Noncommutativity and time-dependent learning weights can both produce order effects; no additive attribution of nonlinear differences.","Signed seed response means are distinct from individual paired trajectory norms, which depend on random coupling. No real market, prediction, causal social inference or wagering. Monte Carlo intervals are simulation error only."]};
}
function compact(r){return {status:r.status,qa:r.qa,linear:r.linear,rows:r.rows.map(x=>{const q=x.checkpoints.at(-1);return {pair:x.pair,L:x.L,context:x.context,mode:x.mode,schedule:x.schedule,a:q.stochastic.co.map(z=>[z.mean,...z.mc95]),d:q.deterministic.co.map(z=>z.mean),local:q.local.map(z=>z.mean),tv:q.stochastic.tv.mean,hhi:q.stochastic.hhi.mean};}),contrasts:r.contrasts.map(x=>{const q=x.checkpoints.at(-1);return {pair:x.pair,L:x.L,context:x.context,mode:x.mode,first:x.first,second:x.second,a:q.a.co.map(z=>[z.mean,...z.mc95]),d:q.d.co.map(z=>z.mean),local:q.r.co.map(z=>z.mean),classification:q.a.target_class};})};}

const p=JSON.parse(readFileSync(process.argv[3],"utf8")),r=run(cfg,p),s=compact(r),old=JSON.parse(readFileSync(process.argv[4],"utf8"));let n=0,max=0;function same(a,b){if(typeof a==="number"){near(a,b,1e-8*Math.max(1,Math.abs(a)));n++;max=Math.max(max,Math.abs(a-b));}else if(a!==null&&typeof a==="object"){req(b&&JSON.stringify(Object.keys(a))===JSON.stringify(Object.keys(b)),"KEYS");for(const k of Object.keys(a))same(a[k],b[k]);}else req(a===b,"VALUE");}same(s,old);mkdirSync(dirname(process.argv[2]),{recursive:true});writeFileSync(process.argv[2],JSON.stringify(r,null,2)+"\n");console.log(JSON.stringify({status:"TEMPORAL_NETWORK_REPLAY",rows:r.rows.length,contrasts:r.contrasts.length,numeric_values:n,max_abs_diff:max,qa:r.qa}));
