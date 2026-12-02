#!/usr/bin/env node
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
function renderAll(D){
 const ink="#233340",muted="#62727c",blue="#246d9d",orange="#bf6a30",green="#237d68",gray="#b5c1c8",grid="#e1e7e9";
 const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
 const fmt=(v,n=2)=>Number(v).toFixed(n);
 const txt=(x,y,s,sz=16,fill=ink,anchor="start",weight=400)=>`<text x="${x}" y="${y}" font-size="${sz}" fill="${fill}" text-anchor="${anchor}" font-weight="${weight}">${esc(s)}</text>`;
 const line=(x,y,x2,y2,c=grid,w=1,dash="")=>`<line x1="${x}" y1="${y}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="${w}" ${dash?`stroke-dasharray="${dash}"`:""}/>`;
 const dot=(x,y,c,r=5)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="white" stroke-width="1"/>`;
 const rect=(x,y,w,h,c)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}"/>`;
 const svg=(title,description,body,height=440)=>`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="${height}" viewBox="0 0 1080 ${height}" role="img"><title>${esc(title)}</title><desc>${esc(description)}</desc><rect width="1080" height="${height}" fill="#fff"/><g font-family="Arial, Helvetica, sans-serif">${txt(28,33,title,23,ink,"start",700)}${body}</g></svg>\n`;
 // Horizontal dot plots with separate null/reference ranges. All data values use a shared panel scale.
 function panel({x=28,y=60,w=500,h=330,title,label,rows,series,domain,ticks,ref=0,log=false,foot="",ranges=false,labelW=135}){
  let out=txt(x,y+18,title,17,ink,"start",700);
  const l=x+labelW,r=x+w-20,top=y+53,bottom=y+h-64;
  const f=v=>log?Math.log10(v):v;
  const sx=v=>l+(f(v)-f(domain[0]))/(f(domain[1])-f(domain[0]))*(r-l);
  for(const t of ticks){out+=line(sx(t),top,sx(t),bottom,grid);out+=txt(sx(t),bottom+21,String(t),12,muted,"middle");}
  if(ref>=domain[0]&&ref<=domain[1])out+=line(sx(ref),top,sx(ref),bottom,muted,1.2,"4 4");
  const dy=(bottom-top)/rows.length;
  rows.forEach((row,i)=>{
    const yy=top+dy*(i+.5);
    out+=txt(x,yy+4,row.label,13,ink);
    if(row.hold){out+=txt(l+8,yy+4,"HOLD",12,muted);return;}
    row.values.forEach((v,j)=>{
      if(v===null||v===undefined)return;
      const d=typeof v==="number"?{value:v}:v;
      if(!Number.isFinite(d.value)||d.value<domain[0]-1e-9||d.value>domain[1]+1e-9)throw Error("out of bounds "+title+" "+row.label+" "+d.value);
      const yp=yy+(j-(series.length-1)/2)*13;
      if(d.range){if(d.range[0]<domain[0]||d.range[1]>domain[1])throw Error("interval clipped");out+=line(sx(d.range[0]),yp,sx(d.range[1]),yp,gray,5);}
      out+=dot(sx(d.value),yp,series[j].c,5.5);
    });
  });
  out+=txt((l+r)/2,bottom+39,label,12,ink,"middle");
  let lx=x;for(const s of series){out+=dot(lx+6,y+h-5,s.c,5)+txt(lx+16,y+h-1,s.name,12,ink);lx+=s.name.length*6.5+35;}
  if(foot)out+=txt(x,y+h+17,foot,11,muted);
  return out;
 }
 const files={};
 const hs=D.hist.results["primary/all"];const labels={"turf/short":"Turf short","turf/middle":"Turf middle","turf/long":"Turf long","dirt/short":"Dirt short","dirt/middle":"Dirt middle","dirt/long":"Dirt long"};
 const hrows=Object.entries(hs).map(([k,v])=>({label:labels[k]+` (${v.matched_contexts})`,hold:!v.results,values:v.results?[v.results.equal_context.winner_percent,v.results.equal_context.median_percent]:[]}));
 const gaps=Object.entries(hs).map(([k,v])=>({label:labels[k],hold:!v.results,values:v.results?[v.results.equal_context.gap_log_percent,v.results.equal_context.iqr_log_percent]:[]}));
 files["fig1-historical.svg"]=svg("Figure 1 | Absolute performance and competitive separation","Primary comparison 2001–05 vs 2016–20; descriptive matched contexts, no sampling intervals.",panel({title:"A  Geometric mean speed",label:"Speed change (%)",rows:hrows,series:[{name:"Winner",c:blue},{name:"Median",c:orange}],domain:[0,1.6],ticks:[0,.4,.8,1.2,1.6]})+panel({x:560,title:"B  Within-race differences",label:"Change × 100 (log scale)",rows:gaps,series:[{name:"Winner–median gap",c:green},{name:"IQR",c:orange}],domain:[-.25,.05],ticks:[-.25,-.15,-.05,.05]})+txt(28,418,"2001–05 → 2016–20; 68 contexts (parentheses), 2,719/2,546 matched races. Long-distance cells HOLD.",12,muted));
 const gn=[["turf/良/稍重","Turf, slightly heavy"],["dirt/良/稍重","Dirt, slightly heavy"],["dirt/良/重","Dirt, heavy"],["dirt/良/不良","Dirt, bad"]];
 const er=gn.map(([k,label])=>{const r=D.env.going[k];return{label,values:["absolute","field","relative"].map(c=>r.order_balanced[c]*100)}});
 const tr=Object.entries(D.transfer.results).flatMap(([yr,r])=>Object.entries(r.axes).map(([k,v])=>({label:`${yr} ${k}`,values:["absolute","relative"].map(c=>100*v.relative_mse_reduction[c])})));
 let b2=panel({x:28,y:60,w:510,h:315,title:"A  Same-horse going switches",label:"Log speed change × 100",rows:er,series:[{name:"Focal",c:blue},{name:"Other field",c:orange},{name:"Relative",c:green}],domain:[-1,2],ticks:[-1,0,1,2],labelW:145});
 b2+=panel({x:555,y:60,w:500,h:565,title:"B  Individual interaction transfer",label:"MSE reduction (%)",rows:tr,series:[{name:"Absolute",c:blue},{name:"Relative",c:green}],domain:[-1.2,.15],ticks:[-1.2,-.8,-.4,0],labelW:135});
 const rr=D.control.results.rider.summary;const ax={l:145,r:505,t:430,b:585};const xx=a=>ax.l+a/.01*(ax.r-ax.l),yy=v=>ax.b-(v+5)/25*(ax.b-ax.t);
 b2+=txt(28,407,"C  Horse × rider: synthetic controls",17,ink,"start",700);
 for(const v of [-5,0,5,10,15,20])b2+=line(ax.l,yy(v),ax.r,yy(v),v===0?muted:grid)+txt(ax.l-9,yy(v)+4,String(v),11,muted,"end");
 for(const a of D.control.amplitudes)b2+=txt(xx(a),ax.b+18,String(a*100),11,muted,"middle");
 for(const [k,c] of [["stable",green],["renewed",orange]]){
  const pts=D.control.amplitudes.map(a=>{const t=rr[k].gains[a===0?"0.0":String(a)].relative;return[xx(a),yy(t.mean*1e6)]});
  b2+=`<polyline fill="none" stroke="${c}" stroke-width="2.5" points="${pts.map(p=>p.join(",")).join(" ")}"/>`+pts.map(p=>dot(...p,c)).join("");
 }
 b2+=txt(28,440,"Gain × 10⁶",11,muted)+txt(325,619,"Imposed log-speed RMS × 100",12,ink,"middle")+dot(48,643,green)+txt(59,647,"Stable",12)+dot(142,643,orange)+txt(153,647,"Renewed",12);
 b2+=txt(28,676,"A: matched descriptive means; B: fixed held-out estimator; C: synthetic target perturbation (8 draws, means).",12,muted);
 files["fig2-environment.svg"]=svg("Figure 2 | Shared responses versus individual transfer","Observed going contrast, adverse transfer and synthetic calibration; synthetic means are not effect estimates.",b2,695);
 const sex=["male","female"],S=[{name:"Male",c:blue},{name:"Female",c:orange}];
 const a3=["entry","intensity","total"].map(k=>({label:k[0].toUpperCase()+k.slice(1),values:sex.map(s=>D.entry.representation[s].observed[k])}));
 const keys=[["rank_given_speed_class_shift","Rank | speed, class"],["speed_given_rank_class_shift","Speed | rank, class"],["evaluation_given_rank_speed_class_shift","Assessment | rank, speed, class"]];
 const t3=keys.map(([k,label])=>({label,values:sex.map(s=>{const t=D.traits.results["pool_class/full"][s].joint.traits[k];return{value:t.total,range:t.null_95}})}));
 files["fig3-sorting.svg"]=svg("Figure 3 | Performance-oriented representation","Stage decomposition and residualized associations; gray intervals are conditional permutation null ranges, not confidence intervals.",panel({title:"A  Entry and intensity",label:"Standardized differential",rows:a3,series:S,domain:[-.2,2],ticks:[0,.5,1,1.5,2]})+panel({x:550,w:505,title:"B  Class-adjusted associations",label:"Standardized differential",rows:t3,series:S,domain:[-.8,1.4],ticks:[-.8,-.4,0,.4,.8,1.2],labelW:220})+txt(28,414,"A: 4,102 / 4,981 supported candidates; B: 3,094 / 4,643. Gray bars in B = central 95% null range.",12,muted));
 const pk=[["rank_rank","Rank ↔ rank"],["speed_speed","Speed ↔ speed"],["speed_residual_speed_residual","Residual speed ↔ residual"],["rank_speed","Rank → speed"],["speed_rank","Speed → rank"]];
 const po=pk.map(([k,label])=>({label,values:sex.map(s=>{const r=D.offspring.results["pool_class/full"].sex[s].traits[k];return{value:r.r,range:r.null_95}})}));
 files["fig4-continuity.svg"]=svg("Figure 4 | Parent–offspring phenotypic continuity","Matched parent and offspring traits; central permutation null intervals, not confidence intervals.",panel({x:95,w:890,h:340,title:"Same-support class-adjusted traits",label:"Within-cell parent–family correlation",rows:po,series:S,domain:[-.5,.5],ticks:[-.5,-.25,0,.25,.5],labelW:210})+txt(95,421,"Male: 21 families / 1,275 child links. Female: 1,189 families / 1,709 child links. Gray = central 95% null.",12,muted),450);
 const g5=["base","rank100","rank50","rank20"].map(k=>({label:"All: "+k,values:sex.map(s=>D.alignment.all_candidates[s].nulls[k].metrics.combined.observed_to_expected)}));
 for(const k of ["rank50","rank50_assessment3"])g5.push({label:"Quote: "+(k==="rank50"?"rank50":"rank50 + assess."),values:sex.map(s=>D.alignment.quote_coverage.full[s].entry_alignment.nulls[k].metrics.combined.observed_to_expected)});
 const c5=[["All candidates",D.cohort.all_candidates.female],["Assessment full",D.cohort.quote_coverage.full.female.transfer],["Assessment ≥80%",D.cohort.quote_coverage.partial80.female.transfer]].map(([label,v])=>{const r=v.pooled["sire/2"];return{label,values:[{value:r.metrics.log_loss_gain,range:r.sire_cluster.log_loss_gain_95}]}});
 files["fig5-lineage.svg"]=svg("Figure 5 | Lineage alignment and cohort transfer","Binary source-parent alignment and fixed held-out female sire-group association; different coverage panels not directly subtractable.",panel({title:"A  Conditional entry alignment",label:"Observed G / exact null expectation",rows:g5,series:S,domain:[1,8],ticks:[1,2,4,6,8],ref:1,labelW:160})+panel({x:560,title:"B  Female sire-group transfer",label:"Held-out log-loss gain",rows:c5,series:[{name:"Sire-group added",c:green}],domain:[0,.08],ticks:[0,.02,.04,.06,.08],labelW:145})+txt(28,414,"A: binary observed entry, not allele variance. B: conditional sire-cluster 95% bootstrap; male/dam pooled HOLD.",12,muted));
 const n6=["unrelated","one_level_source_groups"].map(k=>({label:k==="unrelated"?"Unrelated":"Shared parents",values:sex.map(s=>D.neutral.results[s].models[k].observed_to_balanced_variance)}));
 const g6=["base","performance","entry","performance_entry"].map(k=>({label:k==="performance_entry"?"Performance + entry":k[0].toUpperCase()+k.slice(1),values:sex.map(s=>D.placement.results[s].nulls[k].observed_to_expected_total_variance)}));
 files["fig6-neutral.svg"]=svg("Figure 6 | Conditional synthetic transmission variance","Hypothetical p=.5 alleles and recorded offspring weights, not observed genetic drift.",panel({title:"A  Allocation contrast",label:"Observed / balanced variance (log axis)",rows:n6,series:S,domain:[1,300],ticks:[1,3,10,30,100,300],ref:1,log:true,labelW:125})+panel({x:560,title:"B  Conditional placement nulls",label:"Observed / expected total variance",rows:g6,series:S,domain:[1,2.7],ticks:[1,1.5,2,2.5],ref:1,labelW:155})+txt(28,414,"All values are conditional on synthetic neutral genotypes and actual recorded offspring counts; not measured drift or Ne.",12,muted));
 return files;
}
const manifest=JSON.parse(fs.readFileSync('docs/manuscript/figures/source-manifest.json','utf8'));
const D={};for(const [k,s] of Object.entries(manifest)){const b=fs.readFileSync(s.path);const sha=crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\\0'.replace('\\0','\0'))).update(b).digest('hex');if(sha!==s.blob_sha)throw Error('SOURCE BLOB MISMATCH '+s.path);D[k]=JSON.parse(b).result;}
const out=renderAll(D),dir='docs/manuscript/figures';fs.mkdirSync(dir,{recursive:true});for(const [name,content] of Object.entries(out)){const p=path.join(dir,name);if(process.argv.includes('--check')){if(fs.readFileSync(p,'utf8')!==content)throw Error('FIGURE MISMATCH '+name);}else fs.writeFileSync(p,content);}
console.log('Validated '+Object.keys(out).length+' receipt-derived SVG figures');
