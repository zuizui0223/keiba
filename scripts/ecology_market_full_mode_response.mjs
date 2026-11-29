// Synthetic full focal mode response; research only.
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
  "reps": 64,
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
function simulate(c,graph,mode,ctx,L,w,sh,orientation,d=c.delta,det=false){
 const G=graph.W.length,n=c.n,B=c.batch,T0=c.n*c.initial,sgn=orientation*sh.sgn,a=L*(1-w),b=L*w;
 const x=Array.from({length:G},(_,g)=>{const z=Array(n).fill(c.initial);z[0]+=sgn*d*mode.v[g];z[1]-=sgn*d*mode.v[g];return z;});
 const flow=Array.from({length:G},()=>Array(n).fill(0)),out=[];
 for(let t=0;t<c.batches;t++){
  const pool=graph.W.map(W=>Array.from({length:n},(_,i)=>sum(W.map((v,j)=>v*x[j][i]))));
  const p=x.map((z,g)=>prob(z.map((v,i)=>c.beta*ctx.theta[i]+ctx.news*sh.shared[t*n+i]+a*Math.log(v)+b*Math.log(pool[g][i]))));
  for(let g=0;g<G;g++){
   const inc=Array(n).fill(0);
   if(det)for(let i=0;i<n;i++)inc[i]=B*p[g][i];
   else for(let j=0;j<B;j++)inc[sample(p[g],sh.u[t*G*B+g*B+j])]++;
   for(let i=0;i<n;i++){x[g][i]+=inc[i];flow[g][i]+=inc[i];}
   near(sum(x[g]),T0+(t+1)*B,1e-8);
  }
  if(c.checkpoints.includes(t+1)){
   const N=(t+1)*B,T=T0+N;
   const stock=x.map(z=>(z[0]-z[1])/T),f=flow.map(z=>(z[0]-z[1])/N);
   const pooled=Array.from({length:n},(_,i)=>sum(x.map(z=>z[i]))/(G*T));
   let TV=0;for(let g=0;g<G;g++)for(let h=g+1;h<G;h++)TV+=sum(x[g].map((v,i)=>Math.abs(v-x[h][i])))/(2*T);
   out.push({batch:t+1,stock,f,tv:TV/(G*(G-1)/2),hhi:norm2(pooled)});
  }
 }
 return {out,flow};
}
function paired(c,graph,mode,ctx,L,w,sh,d=c.delta,det=false){
 const a=simulate(c,graph,mode,ctx,L,w,sh,1,d,det),b=simulate(c,graph,mode,ctx,L,w,sh,-1,d,det),T0=c.n*c.initial,D0=2*d/T0,v=mode.v,vv=norm2(v);
 if(w===1&&Math.abs(mode.mu)<1e-12&&!det)req(JSON.stringify(a.flow)===JSON.stringify(b.flow),"HOLD_NULL_MODE");
 return a.out.map((z,i)=>{
  const y=b.out[i],s=z.stock.map((v,j)=>sh.sgn*(v-y.stock[j])/2),f=z.f.map((v,j)=>sh.sgn*(v-y.f[j])/2),N=z.batch*c.batch;
  for(let j=0;j<v.length;j++)near(s[j],(T0*D0*v[j]+N*f[j])/(T0+N),1e-8);
  const gain=dot(s,v)/(vv*D0),newflow=dot(f,v)/vv;
  const residual=s.map((x,j)=>x-gain*D0*v[j]),leak=Math.sqrt(norm2(residual)/(vv*D0*D0));
  return {batch:z.batch,gain,newflow,leak,common_leak:mode.id==="common"?0:sum(s)/v.length/D0,tv:(z.tv+y.tv)/2,hhi:(z.hhi+y.hhi)/2};
 });
}
function tangent(c,ctx,L,k,sh){
 let x=Array(c.n).fill(c.initial),z=[1,-1,...Array(c.n-2).fill(0)],out=[],T0=c.n*c.initial;
 for(let t=0;t<c.batches;t++){
  const p=prob(x.map((a,i)=>c.beta*ctx.theta[i]+ctx.news*sh.shared[t*c.n+i]+L*Math.log(a)));
  const r=z.map((a,i)=>a/x[i]),m=dot(p,r);
  z=z.map((a,i)=>a+c.batch*k*p[i]*(r[i]-m));
  near(sum(z),0,1e-7);
  x=x.map((a,i)=>a+c.batch*p[i]);
  if(c.checkpoints.includes(t+1)){const T=T0+(t+1)*c.batch;out.push({batch:t+1,gain:(z[0]-z[1])*T0/(2*T),norm:Math.sqrt(norm2(z)/2)*T0/T});}
 }
 return out;
}
function uniformOracle(c,k){let g=1,out=[];const T0=c.n*c.initial;for(let t=0;t<c.batches;t++){g*=1+c.batch/(T0+(t+1)*c.batch)*(k-1);if(c.checkpoints.includes(t+1))out.push(g);}return out;}
function simulateAlt(c,graph,mode,ctx,L,w,sh,orientation,d=c.delta,det=false){
 const G=graph.W.length,n=c.n,B=c.batch,T0=c.n*c.initial,sgn=orientation*sh.sgn,a=L*(1-w),b=L*w;
 const x=Array.from({length:G},(_,g)=>{const z=Array(n).fill(c.initial);z[0]+=sgn*d*mode.v[g];z[1]-=sgn*d*mode.v[g];return z;});
 const flow=Array.from({length:G},()=>Array(n).fill(0)),out=[];
 for(let t=0;t<c.batches;t++){
  const pool=graph.W.map(W=>Array.from({length:n},(_,i)=>sum(W.map((v,j)=>v*x[j][i]))));
  const p=x.map((z,g)=>prob(z.map((v,i)=>c.beta*ctx.theta[i]+ctx.news*sh.shared[t*n+i]+a*Math.log(v)+b*Math.log(pool[g][i]))));
  for(let g=0;g<G;g++){
   const inc=Array(n).fill(0);
   if(det)for(let i=0;i<n;i++)inc[i]=B*p[g][i];
   else for(let j=0;j<B;j++)inc[c.order[sample(c.order.map(i=>p[g][i]),sh.u[t*G*B+g*B+j])]]++;
   for(let i=0;i<n;i++){x[g][i]+=inc[i];flow[g][i]+=inc[i];}
   near(sum(x[g]),T0+(t+1)*B,1e-8);
  }
  if(c.checkpoints.includes(t+1)){
   const N=(t+1)*B,T=T0+N;
   const stock=x.map(z=>(z[0]-z[1])/T),f=flow.map(z=>(z[0]-z[1])/N);
   const pooled=Array.from({length:n},(_,i)=>sum(x.map(z=>z[i]))/(G*T));
   let TV=0;for(let g=0;g<G;g++)for(let h=g+1;h<G;h++)TV+=sum(x[g].map((v,i)=>Math.abs(v-x[h][i])))/(2*T);
   out.push({batch:t+1,stock,f,tv:TV/(G*(G-1)/2),hhi:norm2(pooled)});
  }
 }
 return {out,flow};
}

function makeBasis(c,name,g){
 const modes=[...g.modes,c.extraModes[name]].map(m=>({...m,v:m.v.map(v=>v*Math.sqrt(c.G/norm2(m.v)))}));
 const graph={W:g.W,modes};verifyGraph(graph);for(const m of modes)near(norm2(m.v),c.G);return graph;
}
function response(c,g,m,ctx,L,sh,d,kind){
 const fn=kind==="permuted"?simulateAlt:simulate,det=kind==="deterministic",w=1,D0=2*d/(c.n*c.initial);
 const a=fn(c,g,m,ctx,L,w,sh,1,d,det),b=fn(c,g,m,ctx,L,w,sh,-1,d,det);
 if(Math.abs(m.mu)<1e-12){if(det){for(let j=0;j<c.G;j++)for(let i=0;i<c.n;i++)near(a.flow[j][i],b.flow[j][i],1e-8);}else req(JSON.stringify(a.flow)===JSON.stringify(b.flow),"HOLD_ZERO_MODE");}
 return a.out.map((x,t)=>{
  const y=b.out[t],s=x.stock.map((v,j)=>sh.sgn*(v-y.stock[j])/(2*D0)),flow=x.f.map((v,j)=>sh.sgn*(v-y.f[j])/(2*D0));
  const M=g.modes.map(v=>dot(s,v.v)/c.G),F=g.modes.map(v=>dot(flow,v.v)/c.G),i=g.modes.findIndex(v=>v.id===m.id),N=x.batch*c.batch,T=c.n*c.initial;
  near(norm2(M),norm2(s)/c.G,1e-8);for(let j=0;j<c.G;j++)near(M[j],((i===j?T:0)+N*F[j])/(T+N),1e-8);
  const off=M.filter((_,j)=>j!==i),L2=Math.sqrt(norm2(off));
  if(Math.abs(m.mu)<1e-12){near(M[i],T/(T+N),1e-8);near(L2,0,1e-8);}
  return {batch:x.batch,M,F,off:L2,total:Math.sqrt(norm2(M)),common:M[0],diff:Math.sqrt(norm2(M.slice(1))),tv:(x.tv+y.tv)/2,hhi:(x.hhi+y.hhi)/2};
 });
}
function agg(v){
 const M=v.map(x=>x.M),dim=M[0].length,mean=Array.from({length:dim},(_,j)=>stats(M.map(x=>x[j]))),rms=Array.from({length:dim},(_,j)=>Math.sqrt(sum(M.map(x=>x[j]**2))/M.length));
 return {coefficients:mean,rms,off:stats(v.map(x=>x.off)),total:stats(v.map(x=>x.total)),differential:stats(v.map(x=>x.diff)),tv:stats(v.map(x=>x.tv)),hhi:stats(v.map(x=>x.hhi)),flow:Array.from({length:dim},(_,j)=>stats(v.map(x=>x.F[j])))};
}
function swapped(c,sh,P){
 const u=sh.u.slice(),B=c.batch,G=c.G;
 for(let t=0;t<c.batches;t++)for(let g=0;g<G;g++)for(let j=0;j<B;j++)u[t*G*B+g*B+j]=sh.u[t*G*B+P[g]*B+j];
 return {...sh,u};
}
function qa2(c,basis){
 let max=0,detSym=0,relabeled=0;const sh=networkShocks(c,0);
 for(const g of Object.values(basis))for(const m of g.modes)for(const ctx of Object.values(c.contexts))for(const L of c.lambda){
   const z=response(c,g,m,ctx,L,sh,1e-5,"deterministic"),r=tangent(c,ctx,L,L*m.mu,sh),i=g.modes.indexOf(m);
   for(let t=0;t<z.length;t++){const err=Math.abs(z[t].M[i]-r[t].gain)/Math.max(1,Math.abs(r[t].gain));max=Math.max(max,err);near(err,0,2e-6);near(z[t].off,0,2e-6);}
 }
 for(const [name,mid,P] of [["ring","fast",[1,0,3,2]],["modular","slow",[2,3,0,1]]]){
  const g=basis[name],m=g.modes.find(x=>x.id===mid);
  for(let i=0;i<c.G;i++){near(m.v[P[i]],-m.v[i]);for(let j=0;j<c.G;j++)near(g.W[P[i]][P[j]],g.W[i][j]);}
  for(const ctx of Object.values(c.contexts))for(const L of c.lambda)for(const d of c.amplitudes){
   const x=response(c,g,m,ctx,L,sh,d,"stochastic"),y=response(c,g,m,ctx,L,swapped(c,sh,P),d,"stochastic"),z=response(c,g,m,ctx,L,sh,d,"deterministic");
   for(let t=0;t<x.length;t++){const e=Math.abs(x[t].common+y[t].common);relabeled=Math.max(relabeled,e);near(e,0,1e-8);detSym=Math.max(detSym,z[t].off);near(z[t].off,0,1e-8);}
  }
 }
 return {complete_orthonormal_bases:true,finite_difference_scaled_max:max,sign_exchange_automorphism_max_error:relabeled,deterministic_symmetry_off_max:detSym,parseval_and_seed_flow_identity:true,exact_zero_mode_null:true};
}
function run2(c,old){
 const basis=Object.fromEntries(Object.entries(c.graphs).map(([name,g])=>[name,makeBasis(c,name,g)])),qa=qa2(c,basis),bank=Array.from({length:c.reps},(_,r)=>networkShocks(c,r)),rows=[];let bridge=0;
 for(const [context,ctx] of Object.entries(c.contexts))for(const [name,g] of Object.entries(basis))for(const L of c.lambda)for(const d of c.amplitudes)for(const m of g.modes){
  const a=bank.map(sh=>response(c,g,m,ctx,L,sh,d,"stochastic")),z=bank.map(sh=>response(c,g,m,ctx,L,sh,d,"deterministic")),r=bank.map(sh=>tangent(c,ctx,L,L*m.mu,sh)),idx=g.modes.indexOf(m);
  const checkpoints=c.checkpoints.map((t,i)=>({batch:t,stochastic:agg(a.map(x=>x[i])),deterministic:agg(z.map(x=>x[i])),local:stats(r.map(x=>x[i].gain))})),end=checkpoints.at(-1);
  if(d===3&&c.graphs[name].modes.some(v=>v.id===m.id&&Math.abs(norm2(v.v)-c.G)<1e-10)){
   const p=old.all.find(x=>x[0]===context&&x[1]===name&&x[2]===L&&x[3]===1&&x[4]===m.id);req(p,"HOLD_PRIOR");
   for(const [u,v] of [[end.stochastic.coefficients[idx].mean,p[9]],[end.stochastic.coefficients[idx].mc95[0],p[10]],[end.stochastic.coefficients[idx].mc95[1],p[11]],[end.local.mean,p[12]],[end.stochastic.off.mean,p[13]],[end.stochastic.tv.mean,p[14]],[end.stochastic.hhi.mean,p[15]],[end.stochastic.flow[idx].mean*(2*d/80),p[16]]]){near(u,v,1e-8);bridge++;}
  }
  rows.push({context,graph:name,L,d,mode:m.id,mu:m.mu,modes:g.modes.map(v=>v.id),checkpoints});
 }
 req(bridge===288,"HOLD_BRIDGE_COUNT:"+bridge);
 const sensitivity=[],g=basis.ring,m=g.modes.find(x=>x.id==="fast"),P=[1,0,3,2];
 for(const [context,ctx] of Object.entries(c.contexts))for(const d of c.amplitudes)for(const kind of ["stochastic","permuted"]){
  const a=[],sym=[],L=3;
  for(let j=0;j<c.sensitivityReps;j++){
   const sh=networkShocks(c,j),x=response(c,g,m,ctx,L,sh,d,kind).at(-1),y=response(c,g,m,ctx,L,swapped(c,sh,P),d,kind).at(-1);
   near(x.common+y.common,0,1e-8);a.push(x);sym.push((x.common+y.common)/2);
  }
  sensitivity.push({context,d,kind,replicates:c.sensitivityReps,terminal:agg(a),symmetrized_common:stats(sym)});
 }
 return {status:"SYNTHETIC_FULL_MODE_RESPONSE",config:c,qa:{...qa,parent_numeric_parity:bridge},basis,rows,sensitivity,limits:["Complete four-mode basis on four symmetric weighted networks; full sharing omega=1, fixed feedback and two contexts. Input RMS amplitude matched across modes, fractional seed weights for some eigenvectors.","Response matrix projects focal A-minus-B share contrast, not all eight-dimensional outcome directions. Signed coefficients are ensemble means; RMS/off-mode norm are paired-path magnitudes, not directed causal transfer.","Sign-exchange graph symmetry forces expected common coefficient zero for ring alternating/modular between-block inputs under exchangeable random streams; deterministic pure-mode verified for selected symmetric vectors. Alternative inverse-CDF item order preserves each world's marginal categorical law but changes joint coupling; magnitudes depend on coupling, not intrinsically identified by marginals.","No real market, actual display intervention, causal participant claim or empirical threshold. Conditional MC95 describes simulation variability, not real uncertainty."]};
}
function compact2(r){return {status:r.status,qa:r.qa,rows:r.rows.map(x=>{const q=x.checkpoints.at(-1);return {context:x.context,graph:x.graph,L:x.L,d:x.d,mode:x.mode,mu:x.mu,coeff:q.stochastic.coefficients.map(s=>[s.mean,...s.mc95]),rms:q.stochastic.rms,off:q.stochastic.off.mean,det:q.deterministic.coefficients.map(s=>s.mean),det_off:q.deterministic.off.mean,local:q.local.mean};}),sensitivity:r.sensitivity.map(x=>({context:x.context,d:x.d,kind:x.kind,coeff:x.terminal.coefficients.map(s=>[s.mean,...s.mc95]),rms:x.terminal.rms,off:x.terminal.off.mean,diff:x.terminal.differential.mean,sym:x.symmetrized_common}))};}

const prev=JSON.parse(readFileSync(process.argv[3],"utf8")),result=run2(cfg,prev),s=compact2(result),original=JSON.parse(readFileSync(process.argv[4],"utf8"));let n=0,max=0;function same(a,b){if(typeof a==="number"){near(a,b,1e-8*Math.max(1,Math.abs(a)));n++;max=Math.max(max,Math.abs(a-b));}else if(a!==null&&typeof a==="object"){req(b&&JSON.stringify(Object.keys(a))===JSON.stringify(Object.keys(b)),"KEYS");for(const k of Object.keys(a))same(a[k],b[k]);}else req(a===b,"VALUE");}same(original,s);const out=process.argv[2];mkdirSync(dirname(out),{recursive:true});writeFileSync(out,JSON.stringify(result,null,2)+"\n");console.log(JSON.stringify({status:"FULL_MODE_RESPONSE_REPLAY",rows:result.rows.length,numeric_values:n,max_abs_diff:max,qa:result.qa}));
