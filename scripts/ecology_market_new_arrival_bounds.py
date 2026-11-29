#!/usr/bin/env python3
"""Aggregate-only research: continuous conditional new-support composition bounds."""
import json, sys, itertools
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

EPS=1e-8
def req(x,msg):
    if not x: raise ValueError(msg)
def simplex(b):
    l,u=np.array(b["l"],float),np.array(b["u"],float)
    req(np.all(l>0) and np.all(l<=u) and l.sum()<=1+EPS and u.sum()>=1-EPS,"BOX")
    return l,u
def marginal(b):
    l,u=b
    return np.maximum(l,1-u.sum()+u),np.minimum(u,1-l.sum()+l)
def group(b,i,j):
    l,u=b; ids=[i,j]; out=[k for k in range(len(l)) if k not in ids]
    return max(l[ids].sum(),1-u[out].sum()), min(u[ids].sum(),1-l[out].sum())
def relative(b,i,j):
    l,u=marginal(b)
    return (l[i]-u[j])/(l[i]+u[j]),(u[i]-l[j])/(u[i]+l[j])
def direction(p,q):
    return 1 if q[0]>p[1]+EPS else -1 if q[1]<p[0]-EPS else 0
def sign(lo,hi):
    return 1 if lo>EPS else -1 if hi< -EPS else 0
def count(d,sgn):
    d[{1:"positive",-1:"negative",0:"unresolved"}[sgn]]+=1
def counts():
    return {"positive":0,"negative":0,"unresolved":0}
def vec(n,i,j=None,sgn=1.):
    a=np.zeros(n);a[i]=1.
    if j is not None: a[j]=sgn
    return a

class Poly:
    # x=(A=h*p, B=(h+1)*q, h) for flow a=B-A, h=1/(g-1).
    # For pair relative ratio: multiply all x by z=1/(a_i+a_j);
    # then x=(A*z,B*z,h*z,z), with pair sum of B-A=1.
    def __init__(self,p,q,pair=None):
        self.p,self.q=p,q
        l,u=p;v,w=q;n=len(l);self.n=n;self.ratio=pair is not None
        k=2*n+1+int(self.ratio);self.k=k;h=2*n;z=k-1
        A=[];b=[];E=[];d=[]
        for i in range(n):
            for index,coefH,coefZ,rhs,sgn in [(i,l[i],0,0,-1),(i,-u[i],0,0,1),(n+i,v[i],v[i],-v[i],-1),(n+i,-w[i],-w[i],w[i],1)]:
                a=np.zeros(k);a[index]=sgn;a[h]=coefH
                if self.ratio:a[z]=coefZ;rhs=0
                A.append(a);b.append(rhs)
            a=np.zeros(k);a[i]=1;a[n+i]=-1;A.append(a);b.append(0)
        a=np.zeros(k);a[:n]=1;a[h]=-1;E.append(a);d.append(0)
        a=np.zeros(k);a[n:2*n]=1;a[h]=-1
        if self.ratio:a[z]=-1
        E.append(a);d.append(0 if self.ratio else 1)
        if self.ratio:
            a=np.zeros(k);i,j=pair;a[i]=a[j]=-1;a[n+i]=a[n+j]=1;E.append(a);d.append(1)
        self.A=np.array(A);self.b=np.array(b);self.E=np.array(E);self.d=np.array(d);self.solves=0
    def solve(self,c):
        r=linprog(c,A_ub=self.A,b_ub=self.b,A_eq=self.E,b_eq=self.d,bounds=(0,None),method="highs",options={"primal_feasibility_tolerance":1e-9,"dual_feasibility_tolerance":1e-9})
        req(r.success,"HOLD_LP:"+str(r.status))
        req(np.max(self.A@r.x-self.b)<=2e-7 and np.max(np.abs(self.E@r.x-self.d))<=2e-7 and min(r.x)>=-2e-7,"WITNESS")
        req(abs(c@r.x-r.fun)<1e-7,"OBJECTIVE")
        self.solves+=1
        return float(r.fun)
    def flow(self,v):
        c=np.zeros(self.k);c[:self.n]=-v;c[self.n:2*self.n]=v;return c
    def bounds(self,v):
        c=self.flow(v);a,b=self.solve(c),-self.solve(-c)
        req(a<=b+EPS and a>=-1-EPS and b<=1+EPS,"FLOW_RANGE")
        return a,b
    def max_h(self):
        c=np.zeros(self.k);c[2*self.n]=-1
        return -self.solve(c)

def tests():
    p=(np.array([.6,.4]),np.array([.6,.4]));q=(np.array([.3,.7]),np.array([.3,.7]))
    model=Poly(p,q)
    req(abs(model.max_h()-1)<EPS,"H")
    req(np.allclose(model.bounds(vec(2,0)),[0,.3],atol=EPS),"FLOW_ORACLE")
    req(np.allclose(Poly(p,q,(0,1)).bounds(vec(2,0,1,-1)),[-1,-.4],atol=EPS),"RATIO_ORACLE")
    p=(np.array([.4,.3,.3]),np.array([.4,.3,.3]));q=(np.array([.5,.25,.25]),np.array([.5,.25,.25]))
    m=Poly(p,q)
    req(abs(m.max_h()-5)<EPS,"H3")
    req(np.allclose(m.bounds(vec(3,0,1)),[.75,.5+5*.1+.25-5*.05],atol=EPS),"GROUP_ORACLE")
    req(np.allclose(Poly(p,q,(1,2)).bounds(vec(3,1,2,-1)),[0,0],atol=EPS),"ZERO_PAIR_CLOSURE")
    # Pair mass can vanish at h=max_h; ratio domain excludes zero-flow states.
    req(abs(m.bounds(vec(3,1,2))[0])<EPS,"ZERO_PAIR")
    # Independent finite grid oracle for box-simplex relative endpoints.
    b=(np.array([.1,.2,.1]),np.array([.7,.6,.5]));lo,hi=relative(b,0,1)
    grid=[np.array([i,j,10-i-j])/10 for i in range(1,9) for j in range(1,10-i)]
    valid=[v for v in grid if np.all(v>=b[0]-EPS) and np.all(v<=b[1]+EPS)]
    r=[(v[0]-v[1])/(v[0]+v[1]) for v in valid]
    req(abs(min(r)-lo)<EPS and abs(max(r)-hi)<EPS,"RATIO_BOX_ORACLE")
    return True

def width(a):
    return float(np.mean(a))
def analyze(row,name):
    boxes=row["models"][name];p,q=simplex(boxes["p"]),simplex(boxes["q"])
    n=row["n"];m=Poly(p,q);h=m.max_h();req(h>EPS,"NO_GROWTH_BOUND")
    g=1+1/h
    if name=="floor":req(abs(g-row["parent_growth_lower"])<1e-7,"PR127_GROWTH_PARITY")
    pl,pu=marginal(p);ql,qu=marginal(q)
    indiv=counts();mass=counts();internal=counts();diff=counts();rank=counts()
    widths={"individual_flow":[],"individual_later":[],"pair_mass_flow":[],"pair_mass_later":[],"pair_relative_flow":[],"pair_relative_later":[]}
    stable_order=0;possible_inversion=0;opposed_mass_internal=0;zero_pair=0;ratio_solved=0;lp=0
    for i in range(n):
        z=m.bounds(vec(n,i));count(indiv,direction((pl[i],pu[i]),(ql[i],qu[i])))
        widths["individual_flow"].append(z[1]-z[0]);widths["individual_later"].append(qu[i]-ql[i])
        req(z[0]<=ql[i]+EPS and z[1]>=qu[i]-EPS,"CLOSURE_LATER")
    for i,j in itertools.combinations(range(n),2):
        pM,qM=group(p,i,j),group(q,i,j);pr,qr=relative(p,i,j),relative(q,i,j)
        aM=m.bounds(vec(n,i,j));aD=m.bounds(vec(n,i,j,-1))
        md=direction(pM,qM);rd=direction(pr,qr)
        count(mass,md);count(internal,rd);count(diff,sign(*aD))
        widths["pair_mass_flow"].append(aM[1]-aM[0]);widths["pair_mass_later"].append(qM[1]-qM[0])
        req(aM[0]<=qM[0]+EPS and aM[1]>=qM[1]-EPS,"CLOSURE_PAIR")
        if aM[0]<=EPS:zero_pair+=1
        if aM[1]>EPS:
            rr=Poly(p,q,(i,j));aR=rr.bounds(vec(n,i,j,-1));lp+=rr.solves;ratio_solved+=1
            req(aR[0]<=qr[0]+EPS and aR[1]>=qr[1]-EPS,"CLOSURE_RELATIVE")
            widths["pair_relative_flow"].append(aR[1]-aR[0]);widths["pair_relative_later"].append(qr[1]-qr[0])
        # Orient to the earlier robustly higher share ONLY when order also persists later.
        ps,qs=sign(*pr),sign(*qr)
        if ps and ps==qs:
            stable_order+=1
            # New-arrival rank inversion is possible in closure if signed
            # difference can be strictly opposite, not forced given g->infinity.
            if (ps==1 and aD[0]<-EPS) or (ps==-1 and aD[1]>EPS):possible_inversion+=1
            if md and rd and md!=ps*rd:opposed_mass_internal+=1
    lp+=m.solves
    return {"race":row["race"],"from":row["from"],"to":row["to"],"n":n,"pairs":n*(n-1)//2,"conditional_growth_lower":g,
            "individual_arrival_vs_both_stocks":indiv,"pair_attention_arrival_vs_both_stocks":mass,
            "pair_signed_internal_arrival_vs_both_stocks":internal,"new_arrival_pair_signed_rank":diff,
            "stable_robust_stock_order_pairs":stable_order,"stable_order_possible_new_rank_inversion":possible_inversion,
            "stable_order_opposed_pair_attention_vs_internal_change":opposed_mass_internal,
            "zero_pair_flow_feasible_in_closure":zero_pair,"pair_relative_bounds_solved":ratio_solved,
            "mean_interval_widths":{k:width(v) for k,v in widths.items()},"LP_solves":lp}

def run(data):
    tests();req(data["schema"]=="PRIVATE_BOXES_V1" and data["source_blobs"]==20 and len(data["rows"])==7,"PARENT")
    results={}
    for mode in ["floor","widened"]:
        rows=[analyze(r,mode) for r in data["rows"]]
        out={"rows":rows,"totals":{}}
        for key in ["individual_arrival_vs_both_stocks","pair_attention_arrival_vs_both_stocks","pair_signed_internal_arrival_vs_both_stocks","new_arrival_pair_signed_rank"]:
            out["totals"][key]={k:sum(r[key][k] for r in rows) for k in ["positive","negative","unresolved"]}
        for key in ["n","pairs","stable_robust_stock_order_pairs","stable_order_possible_new_rank_inversion","stable_order_opposed_pair_attention_vs_internal_change","zero_pair_flow_feasible_in_closure","pair_relative_bounds_solved","LP_solves"]:
            out["totals"][key]=sum(r[key] for r in rows)
        out["totals"]["mean_interval_widths"]={k:sum(r["mean_interval_widths"][k]*r["n" if k.startswith("individual") else "pairs"] for r in rows)/sum(r["n" if k.startswith("individual") else "pairs"] for r in rows) for k in rows[0]["mean_interval_widths"]}
        results[mode]=out
    req(results["floor"]["totals"]["pairs"]==614,"PAIR_COUNT")
    return {"status":"CONDITIONAL_NEW_ARRIVAL_PARTIAL_IDENTIFICATION","qa":{"synthetic_oracles":True,"LP_primal_witnesses":True,"PR127_stock_bound_parity":True,"source_blob_integrity":True,"later_share_closure":True},"parent_numeric_parity":data["parent_numeric_parity"],"results":results,
      "limits":["Same one-date archived quotes and seven intervals. No actual vote counts, external news clocks or participants.","Conditional .8 single-winner floor quote box; widened sensitivity extends both endpoints by .05. Neither is a verified measurement model. No cancellation, refund, revision, exceptional payout or negative cumulative stock assumed.","Continuous relaxation including h=0 (g tends to infinity). Strict rank inversion possible means existence, not actual or likely. No finite upper stock ratio.","Signed internal comparison conditional on positive pair flow; when robust change holds, positive pair flow follows from nonzero relative change. Positive/negative pair signs refer to arbitrary fixed numbering, not ability or preference of evaluator.","All LP bounds are separate marginal extrema; cannot combine extrema across individuals/pairs as a joint feasible composition. Numeric tolerance 1e-8 for strict classifications, no sampling CI, pairs dependent. No raw individual outputs, outcome or betting advice."]}
if __name__=="__main__":
    data=json.loads(Path(sys.argv[1]).read_text());result=run(data)
    Path(sys.argv[2]).parent.mkdir(parents=True,exist_ok=True)
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,separators=(",",":"),allow_nan=False))
