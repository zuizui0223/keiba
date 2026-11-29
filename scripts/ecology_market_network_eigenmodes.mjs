// Synthetic network eigenmode analysis, research only.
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
    0,
    0.3333333333333333,
    0.5,
    0.6666666666666666,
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
function qa(c,prior){
 const sh=networkShocks(c,0);let maxFD=0,checks=0;
 for(const graph of Object.values(c.graphs)){
  verifyGraph(graph);
  for(const mode of graph.modes)for(const L of c.lambda)for(const w of c.omega){
   const k=L*(1-w+w*mode.mu),q=tangent(c,c.contexts.uniform,L,k,sh),u=uniformOracle(c,k);
   for(let i=0;i<u.length;i++){near(q[i].gain,u[i],1e-8);near(q[i].norm,Math.abs(u[i]),1e-8);}
   if([0,.5,1].includes(w))for(const ctx of Object.values(c.contexts)){
    const f=paired(c,graph,mode,ctx,L,w,sh,1e-5,true),q=tangent(c,ctx,L,k,sh);
    for(let i=0;i<f.length;i++){const e=Math.abs(f[i].gain-q[i].gain)/Math.max(1,Math.abs(q[i].gain));maxFD=Math.max(maxFD,e);near(e,0,2e-6);near(f[i].leak,0,2e-6);checks++;}
   }
  }
 }
 // Reproduce original 2-world PR132 endpoint using unchanged original shock generator.
 const cc={...c,G:2,seed:20261129,delta:4},g={W:[[.5,.5],[.5,.5]],modes:[]},mode={id:"anti",mu:0,v:[1,-1]},bridge=[];
 for(const [L,w] of [[1.5,0],[3,.5]]){
  const old=prior.rows.find(x=>x.alpha===L*(1-w)&&x.gamma===L*w&&x.local_sigma===0);req(old,"PARENT_ROW");
  const a=Array.from({length:256},(_,r)=>paired(cc,g,mode,c.contexts.shared_news,L,w,shocks(cc,cc.seed,r)));
  for(let i=0;i<c.checkpoints.length;i++)for(const [k,scale,key] of [["newflow",1,"randomized_flow_effect"],["gain",.1,"randomized_stock_effect"]]){
   const z=stats(a.map(x=>x[i][k]*scale)),p=old.checkpoints[i][key];near(z.mean,p.mean);near(z.sd,p.sd);z.mc95.forEach((v,j)=>near(v,p.mc95[j]));bridge.push({L,w,batch:c.checkpoints[i],metric:key,mean:z.mean});
  }
 }
 return {graph_eigenpairs:true,uniform_oracle:true,finite_difference_scaled_max:maxFD,finite_difference_checks:checks,parent_PR132_256_replicate_bridges:bridge,exact_seed_flow_identity:true};
}
function run(c,prior){
 const checks=qa(c,prior),bank=Array.from({length:c.reps},(_,r)=>networkShocks(c,r)),rows=[];
 for(const [context,ctx] of Object.entries(c.contexts))for(const [name,g] of Object.entries(c.graphs))for(const L of c.lambda)for(const w of c.omega)for(const mode of g.modes){
  const k=L*(1-w+w*mode.mu),ref=bank.map(sh=>tangent(c,ctx,L,k,sh)),a=bank.map(sh=>paired(c,g,mode,ctx,L,w,sh));
  const checkpoints=c.checkpoints.map((t,i)=>({batch:t,reference_gain:stats(ref.map(x=>x[i].gain)),reference_norm:stats(ref.map(x=>x[i].norm)),...Object.fromEntries(["gain","newflow","leak","common_leak","tv","hhi"].map(key=>[key,stats(a.map(x=>x[i][key]))]))}));
  const last=checkpoints.at(-1),cl=z=>z.mc95[0]>1?"amplify":z.mc95[1]<1?"attenuate":"unresolved";
  rows.push({context,graph:name,L,w,mode:mode.id,mu:mode.mu,k,uniform_local_boundary:k>1+1e-12?"amplify":k<1-1e-12?"attenuate":"neutral",finite_class:cl(last.gain),checkpoints});
 }
 const counts={};
 for(const context of Object.keys(c.contexts)){
  const x=rows.filter(v=>v.context===context),z={amplify:0,attenuate:0,unresolved:0,uniform_comparable:0,uniform_agree:0};
  for(const r of x){z[r.finite_class]++;if(r.uniform_local_boundary!=="neutral"&&r.finite_class!=="unresolved"){z.uniform_comparable++;if(r.uniform_local_boundary===r.finite_class)z.uniform_agree++;}}
  counts[context]=z;
 }
 return {status:"SYNTHETIC_NETWORK_EIGENMODE_STABILITY",config:c,qa:checks,rows,counts,limits:["Four symmetric row-stochastic weighted networks, identical menu and group size. Diagonal/self-weight differs between networks; contrast is weighted information matrix, not graph shape alone at fixed off-diagonal exposure.","Uniform eigenmode threshold is local. Finite stochastic perturbations may mix modes, measured by focal projection residual, and shared news/heterogeneous ability change reference trajectory. Common orientation and other modes separately intervened; do not infer spontaneous synchrony or a global phase.","Only three representative modes per graph, not exhaustive spectrum simulation. Network sharing parameter weights W including diagonal. No real market, participants, prices, race forecast, or causal inference. Monte Carlo intervals conditional on synthetic cells."]};
}
function compact(r){return {status:r.status,qa:r.qa,counts:r.counts,selected:r.rows.filter(x=>x.context==="uniform"&&x.L===1.5&&x.w===1).map(x=>({graph:x.graph,mode:x.mode,mu:x.mu,k:x.k,gain:x.checkpoints.at(-1).gain,reference:x.checkpoints.at(-1).reference_gain.mean,leak:x.checkpoints.at(-1).leak.mean})),all:r.rows.map(x=>{const q=x.checkpoints.at(-1);return [x.context,x.graph,x.L,x.w,x.mode,x.mu,x.k,x.uniform_local_boundary,x.finite_class,q.gain.mean,...q.gain.mc95,q.reference_gain.mean,q.leak.mean,q.tv.mean,q.hhi.mean,q.newflow.mean];})};}

const prior=JSON.parse(readFileSync(process.argv[3],"utf8"));const result=run(cfg,prior),s=compact(result);const original=JSON.parse(readFileSync(process.argv[4],"utf8"));let n=0,max=0;function same(a,b){if(typeof a==="number"){near(a,b,1e-8*Math.max(1,Math.abs(a)));n++;max=Math.max(max,Math.abs(a-b));}else if(a!==null&&typeof a==="object"){req(b&&JSON.stringify(Object.keys(a))===JSON.stringify(Object.keys(b)),"KEYS");for(const k of Object.keys(a))same(a[k],b[k]);}else req(a===b,"VALUE");}same(original,s);const out=process.argv[2]||"tmp/market-network-eigenmodes.json";mkdirSync(dirname(out),{recursive:true});writeFileSync(out,JSON.stringify(result,null,2)+"\n");console.log(JSON.stringify({status:"NETWORK_EIGENMODE_REPLAY",rows:result.rows.length,numeric_values:n,max_abs_diff:max,qa:result.qa,counts:result.counts}));
