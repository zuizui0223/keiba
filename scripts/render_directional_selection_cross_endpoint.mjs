#!/usr/bin/env node
import fs from 'node:fs';
import crypto from 'node:crypto';
function renderS2(D){
 const ink="#233340",muted="#647680",blue="#246d9d",green="#237d68",grid="#e1e7e9",gray="#aab7be";
 const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
 const txt=(x,y,s,n=13,c=ink,a="start",w=400)=>`<text x="${x}" y="${y}" font-size="${n}" fill="${c}" text-anchor="${a}" font-weight="${w}">${esc(s)}</text>`;
 const line=(x,y,a,b,c=grid,w=1,dash="")=>{if(![x,y,a,b].every(Number.isFinite))throw Error("invalid line");return `<line x1="${x}" y1="${y}" x2="${a}" y2="${b}" stroke="${c}" stroke-width="${w}"${dash?' stroke-dasharray="'+dash+'"':""}/>`;};
 const dot=(x,y,c)=>`<circle cx="${x}" cy="${y}" r="5.5" fill="${c}" stroke="white" stroke-width="1"/>`;
 let s=txt(28,34,"Supplementary Figure S2 | Same-horse, same-information family association",23,ink,"start",700)+txt(28,59,"Held-out female birth cohorts; conditional source-sire cluster intervals; positive = lower squared error",14,muted);
 const primary=D.results["3"].sex.female.pooled["2"].results;
 const panels=[{x:28,w:510,title:"A   Fractional gain by feature set",subtitle:"Primary female panel (n = "+primary.candidates.toLocaleString("en-US")+")",domain:[-6,13],ticks:[-5,0,5,10],label:"Squared-error reduction (%)",rows:["C","CP","CQ","CPQ"].map(mode=>({label:mode,vals:[{v:primary.contrasts[mode+"_assessment_fractional_gain"],c:blue},{v:primary.contrasts[mode+"_entry_fractional_gain"],c:green}]}))},
 {x:565,w:525,title:"B   Entry minus assessment gain",subtitle:"Depth and shrinkage sensitivity",domain:[-2,10],ticks:[-2,0,2,4,6,8,10],label:"Fractional gain difference (percentage points)",rows:[["3","2"],["3","10"],["2","2"],["2","10"]].map(([k,p])=>({label:k+" prior; penalty "+p,vals:["CP","CPQ"].map((mode,i)=>({v:D.results[k].sex.female.pooled[p].results.contrasts[mode+"_entry_minus_assessment"],c:i?green:blue}))}))}];
 for(const p of panels){
  const l=p.x+135,r=p.x+p.w-20,top=145,bot=340,scale=v=>l+(v-p.domain[0])/(p.domain[1]-p.domain[0])*(r-l);
  s+=txt(p.x,99,p.title,17,ink,"start",700)+txt(p.x,120,p.subtitle,12,muted);
  for(const q of p.ticks){s+=line(scale(q),top,scale(q),bot,q===0?muted:grid,q===0?1.3:1,q===0?"4 4":"")+txt(scale(q),bot+19,q,11,muted,"middle");}
  p.rows.forEach((row,i)=>{let yy=top+(i+.5)*(bot-top)/p.rows.length;s+=txt(p.x,yy+4,row.label,12,ink);row.vals.forEach(({v,c},j)=>{const y=yy+(j-.5)*15,val=v.mean*100,ci=v.conditional_cluster_95.sire.map(x=>x*100);if(Math.min(val,...ci)<p.domain[0]||Math.max(val,...ci)>p.domain[1])throw Error("clipped interval");s+=line(scale(ci[0]),y,scale(ci[1]),y,gray,4)+dot(scale(val),y,c);});});
  s+=txt((l+r)/2,bot+38,p.label,12,ink,"middle");
 }
 s+=dot(41,405,blue)+txt(53,409,"Archived assessment",12)+dot(202,405,green)+txt(214,409,"Observed offspring entry",12)
 +dot(578,405,blue)+txt(590,409,"CP: prior own performance",12)+dot(793,405,green)+txt(805,409,"CPQ: both histories",12)
 +txt(28,444,"C = context/management; P = earlier own rank and relative speed; Q = earlier archived assessment.",12,muted)
 +txt(28,466,"Identical supported candidates and information within each comparison. Male pooled comparison HOLD (rare entry positives).",12,muted)
 +txt(28,488,"Different outcome models and losses: fractional improvement is not mutual information or a causal effect.",12,muted);
 return `<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="510" viewBox="0 0 1120 510" role="img"><title>Same-support cross-endpoint comparison</title><desc>Fractional gains and paired conditional sire-cluster intervals, four female depth and shrinkage lanes.</desc><rect width="1120" height="510" fill="white"/><g font-family="Arial, Helvetica, sans-serif">${s}</g></svg>\n`;
}
const src='docs/evidence/same-support-assessment-entry-20261202.json',bytes=fs.readFileSync(src);
const sha=crypto.createHash('sha1').update(Buffer.from('blob '+bytes.length+'\0')).update(bytes).digest('hex');
if(sha!=='0e6de3cba61feeff6cef0b9bfce348706936af34')throw Error('source blob mismatch');
const file='docs/manuscript/figures/supp2-cross-endpoint.svg',svg=renderS2(JSON.parse(bytes).result);
if(process.argv.includes('--check')){if(fs.readFileSync(file,'utf8')!==svg)throw Error('S2 mismatch');}else fs.writeFileSync(file,svg);
console.log('Supplement S2 exact regeneration passed');
