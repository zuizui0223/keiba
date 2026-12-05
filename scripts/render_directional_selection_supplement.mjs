#!/usr/bin/env node
import fs from 'node:fs';
import crypto from 'node:crypto';
function render(D){
 const [a,b]=D;
 const ink="#233340",muted="#647680",blue="#246d9d",orange="#bf6a30",grid="#e1e7e9";
 const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
 const txt=(x,y,s,n=14,c=ink,anchor="start",weight=400)=>`<text x="${x}" y="${y}" font-size="${n}" fill="${c}" text-anchor="${anchor}" font-weight="${weight}">${esc(s)}</text>`;
 const line=(x1,y1,x2,y2,c=grid,w=1,dash="")=>{
   if(![x1,y1,x2,y2].every(Number.isFinite))throw Error("invalid line coordinates");
   return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="${w}"${dash?' stroke-dasharray="'+dash+'"':""}/>`;
 };
 const dot=(x,y,c)=>`<circle cx="${x}" cy="${y}" r="5" fill="${c}" stroke="white" stroke-width="1"/>`;
 let body=txt(28,34,"Supplementary Figure S1 | Experience and additional family association",23,ink,"start",700)+txt(28,59,"Paired held-out contrasts on continuing horses; conditional source-sire bootstrap intervals",14,muted);
 const rows=[{k:"3",sex:"female",label:"3 + 3 starts, female",c:orange},{k:"3",sex:"male",label:"3 + 3 starts, male",c:blue},{k:"2",sex:"female",label:"2 + 2 starts, female",c:orange},{k:"2",sex:"male",label:"2 + 2 starts, male",c:blue}];
 const panels=[
 {x:28,w:340,title:"A   Early minus late assessment",sub:"Common realized controls",range:[-.01,.09],ticks:[-.01,0,.03,.06,.09],unit:"Standardized MSE gain contrast",get:r=>a.results[r.k].sex[r.sex].direct_pooled["common/2"].results.early_minus_late},
 {x:390,w:340,title:"B   Same later assessment target",sub:"Attenuation after prior performance",range:[-.02,.07],ticks:[-.02,0,.02,.04,.06],unit:"Standardized MSE gain contrast",get:r=>b.results[r.k].sex[r.sex].pooled["2"].results.contrasts.CP_group_attenuation},
 {x:752,w:340,title:"C   Observed offspring entry",sub:"Late minus early assessment group gain",range:[-.004,.02],ticks:[-.004,0,.008,.016],unit:"Log-loss gain contrast",get:r=>a.results[r.k].sex[r.sex].entry_pooled["2"].results?.late_minus_early_group_gain}
 ];
 for(const p of panels){
   const l=p.x+125,r=p.x+p.w-13,top=153,bottom=367;
   const sx=v=>l+(v-p.range[0])/(p.range[1]-p.range[0])*(r-l);
   body+=txt(p.x,99,p.title,16,ink,"start",700)+txt(p.x,123,p.sub,12,muted);
   for(const t of p.ticks){const x=sx(t);body+=line(x,top,x,bottom,t===0?muted:grid,t===0?1.3:1,t===0?"4 4":"")+txt(x,bottom+21,String(t),10,muted,"middle");}
   for(let i=0;i<rows.length;i++){
     const q=rows[i],y=top+(i+.5)*(bottom-top)/rows.length,z=p.get(q);
     body+=txt(p.x,y+4,q.label,11,ink);
     if(!z){body+=txt(l+8,y+4,"HOLD",11,muted);continue;}
     const v=z.mean,ci=z.conditional_cluster_95.sire;
     if(!ci||Math.min(v,...ci)<p.range[0]||Math.max(v,...ci)>p.range[1])throw Error("clipped interval");
     body+=line(sx(ci[0]),y,sx(ci[1]),y,"#aab7be",4)+dot(sx(v),y,q.c);
   }
   body+=txt((l+r)/2,414,p.unit,11,ink,"middle");
 }
 body+=txt(28,449,"Primary: 3 + 3 matched starts; 1,943 female and 2,635 male supported candidates. 2 + 2: 2,870 / 3,505.",12,muted)
 +txt(28,470,"C: males lack pooled entry support. A uses later realized controls; B excludes current/future outcomes from features.",12,muted)
 +txt(28,491,"All estimates are model-dependent and observational. Intervals condition on fitted models; panels have different estimands.",12,muted);
 return `<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="510" viewBox="0 0 1120 510" role="img"><title>Experience-stage family association</title><desc>Three panels with paired conditional contrasts for PR158 and PR159, preserving male entry HOLD and uncertainty.</desc><rect width="1120" height="510" fill="white"/><g font-family="Arial, Helvetica, sans-serif">${body}</g></svg>\n`;
}
const sources=[{"path":"docs/evidence/experience-lineage-assessment-20261202.json","sha":"56162062ca4a330cd6ffe73cc638d0e97450bb7f"},{"path":"docs/evidence/prior-history-lineage-substitution-20261202.json","sha":"f12ecbd8e7b5ed48c7b5e736dd398dd7f8465bfa"}];
const D=sources.map(s=>{const b=fs.readFileSync(s.path);const sha=crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex');if(sha!==s.sha)throw Error('source blob mismatch '+s.path);return JSON.parse(b).result;});
const file='docs/manuscript/figures/supp1-experience.svg',svg=render(D);
if(process.argv.includes('--check')){if(fs.readFileSync(file,'utf8')!==svg)throw Error('supplement mismatch');}else fs.writeFileSync(file,svg);
console.log('Supplement S1 exact regeneration passed');
