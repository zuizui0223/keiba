#!/usr/bin/env node
import fs from 'node:fs';
import crypto from 'node:crypto';
function renderAll(D){
 const [seq,joint,cal,filter,place]=D,ink="#233340",muted="#62727c",blue="#246d9d",green="#237d68",gray="#aab7be",grid="#e1e7e9";
 const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
 const txt=(x,y,s,n=14,c=ink,a="start",w=400)=>`<text x="${x}" y="${y}" font-size="${n}" fill="${c}" text-anchor="${a}" font-weight="${w}">${esc(s)}</text>`;
 const line=(x,y,a,b,c=grid,w=1,dash="")=>{if(![x,y,a,b].every(Number.isFinite))throw Error("invalid coordinates");return `<line x1="${x}" y1="${y}" x2="${a}" y2="${b}" stroke="${c}" stroke-width="${w}"${dash?' stroke-dasharray="'+dash+'"':""}/>`};
 const dot=(x,y,c,r=5)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="white" stroke-width="1"/>`;
 const svg=(title,desc,body,height)=>`<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="${height}" viewBox="0 0 1120 ${height}" role="img"><title>${esc(title)}</title><desc>${esc(desc)}</desc><rect width="1120" height="${height}" fill="white"/><g font-family="Arial, Helvetica, sans-serif">${txt(28,34,title,22,ink,"start",700)}${body}</g></svg>\n`;
 function axis(l,r,t,b,domain,ticks,ref,format=x=>String(x)){
   const s=v=>l+(v-domain[0])/(domain[1]-domain[0])*(r-l);let body="";
   for(const x of ticks)body+=line(s(x),t,s(x),b,grid)+txt(s(x),b+19,format(x),11,muted,"middle");
   body+=line(s(ref),t,s(ref),b,muted,1.4,"4 4");
   return {s,body,range:domain};
 }
 function mark(a,y,mean,ci,color){if(![mean,...ci].every(Number.isFinite)||Math.min(mean,...ci)<a.range[0]-1e-10||Math.max(mean,...ci)>a.range[1]+1e-10)throw Error("clipped interval "+[mean,...ci]);return line(a.s(ci[0]),y,a.s(ci[1]),y,gray,4)+dot(a.s(mean),y,color,5.4);}
 const rows=[];
 for(const p of ["2","10"]){const z=seq.results["3"].sex.female.pooled[p].results.contrasts;rows.push({label:"Sequential, λ="+p+(p==="2"?" *":""),a:z.CP_assessment_fractional_gain,e:z.CP_entry_fractional_gain,c:z.CP_entry_minus_assessment});}
 for(const p of ["2","10","50"]){const z=joint.results["3"].female.pooled[p].results.contrasts;rows.push({label:"Joint, λ="+p+(p==="2"?" *":""),a:z.CP_a_joint,e:z.CP_e_joint,c:z.CP_contrast_joint});}
 for(const k of ["0.1","0.5","2.0"]){const z=cal.results["3"].female.pooled[k].results.contrasts;rows.push({label:"Calibrated, κ="+k+(k==="0.5"?" *":""),a:z.CP_a_gain,e:z.CP_e_gain,c:z.CP_entry_minus_assessment});}
 const A=axis(198,548,128,450,[-5,10],[-5,0,5,10],0),B=axis(627,1085,128,450,[-2,9],[-2,0,2,4,6,8],0);
 let s=txt(28,59,"Same 1,943 females, same prior performance and context (CP), conditional source-sire 95% intervals",14,muted)
 +txt(28,99,"A   Separate fractional squared-error gains",17,ink,"start",700)
 +txt(601,99,"B   Entry minus assessment",17,ink,"start",700)+A.body+B.body;
 rows.forEach((r,i)=>{const y=148+40*i;s+=txt(28,y+4,r.label,13,ink,"start",r.label.endsWith("*")?700:400);if(i===2||i===5)s+=line(28,y-20,1085,y-20,grid,1);const mm=(z)=>[100*z.mean,z.conditional_cluster_95.sire.map(v=>100*v)];s+=mark(A,y-7,...mm(r.a),blue)+mark(A,y+7,...mm(r.e),green)+mark(B,y,...mm(r.c),ink);});
 s+=txt(373,491,"Fractional error reduction (%)",13,ink,"middle")+txt(856,491,"Paired difference (percentage points)",13,ink,"middle")
 +dot(40,518,blue)+txt(53,522,"Archived assessment",13)+dot(223,518,green)+txt(236,522,"Observed offspring entry",13)
 +txt(602,522,"* Prespecified primary within each protocol",13,muted)
 +txt(28,550,"Calibrated κ matches conditional local shrinkage, not joint effective degrees of freedom.",12,muted)
 +txt(28,572,"The calibrated primary entry gain is supported; the paired difference remains unresolved. Male pooled lanes HOLD.",12,muted)
 +txt(28,594,"Intervals condition on fitted models. Different outcome losses are not equivalent information quantities.",12,muted);
 const f=filter.results.female.transitions, p=place.results.female.nulls.rank20_exact_B;
 const ar=[["Repeat age-window *",f.age2_to_both.thinning.rank20_childbirth.metrics.combined_G,f.age2_to_both.thinning.rank20_childbirth.metrics.combined_G.null_mean],["Early-only visibility",f.all_to_age2.thinning.rank20_childbirth.metrics.combined_G,f.all_to_age2.thinning.rank20_childbirth.metrics.combined_G.null_mean],["JRA, child thinning",f.all_to_JRA.thinning.rank20_childbirth.metrics.combined_G,f.all_to_JRA.thinning.rank20_childbirth.metrics.combined_G.null_mean],["JRA, count fixed",p.metrics.combined_G,p.exact_expected_G.combined_G]];
 const C=axis(198,555,139,351,[.9,1.15],[.9,.95,1,1.05,1.1,1.15],1,x=>x.toFixed(2));
 // Early-only observed ratio ~.935, lower null bound .923; all ranges retained.
 const E=axis(762,1085,139,351,[.9,1.15],[.9,.95,1,1.05,1.1,1.15],1,x=>x.toFixed(2));
 let z=txt(28,59,"Female candidate census; rank20-conditioned nulls; all values relative to each test's own null expectation",14,muted)
 +txt(28,100,"A   Record-domain sensitivity",17,ink,"start",700)+txt(28,120,"Link thinning and count-preserving placement",12,muted)
 +txt(602,100,"B   JRA count-fixed components",17,ink,"start",700)+txt(602,120,"378 mixed-binary parents; 120 strata",12,muted)+C.body+E.body;
 ar.forEach(([label,v,e],i)=>{const y=166+i*51;z+=txt(28,y+4,label,13,ink,"start",i===0?700:400)+mark(C,y,v.observed/e,v.null_central95.map(x=>x/e),i===3?green:blue);});
 for(const [i,k] of ["combined_G","sire_G","dam_G"].entries()){const v=p.metrics[k],e=p.exact_expected_G[k],y=166+i*70;z+=txt(602,y+4,["Combined G","Shared sire","Shared dam"][i],13)+mark(E,y,v.observed/e,v.null_central95.map(x=>x/e),green);}
 z+=txt(376,394,"Observed / expected G",13,ink,"middle")+txt(924,394,"Observed / expected G",13,ink,"middle")
 +dot(40,421,blue)+txt(53,425,"Child-link thinning",13)+dot(227,421,green)+txt(240,425,"Parent count-vector permutation",13)
 +line(602,421,645,421,gray,4)+txt(654,425,"Central 95% null range (not CI)",13,ink)
 +txt(28,456,"* Frozen continuation primary: unresolved. JRA restriction is a secondary observation diagnostic.",12,muted)
 +txt(28,478,"JRA count-fixed null: 1,626 represented parents, 2,714 links and inverse HHI 1,386.11 in every draw.",12,muted)
 +txt(28,500,"Each null has its own expectation; this is not a common-denominator trend. Male count-fixed lanes HOLD.",12,muted)
 +txt(28,522,"No never-raced denominator, actual reproductive census, survival or causal JRA effect.",12,muted);
 return {"supp3-estimator-robustness.svg":svg("Supplementary Figure S3 | Estimator and shrinkage sensitivity","CP primary female panel. Separate assessment/entry gains and paired contrasts under sequential, joint and curvature-calibrated fits.",s,615),"supp4-observation-placement.svg":svg("Supplementary Figure S4 | Observation filters and family placement","All fixed female record filters, including unresolved repeat-age result; JRA count-preserving combined and family components, null ranges not confidence intervals.",z,545)};
}
const src=[{"path":"docs/evidence/same-support-assessment-entry-20261202.json","sha":"0e6de3cba61feeff6cef0b9bfce348706936af34"},{"path":"docs/evidence/joint-lineage-cross-endpoint-20261204.json","sha":"73b3800ec2c0b432435797d23c283648b57c4113"},{"path":"docs/evidence/curvature-matched-lineage-20261204.json","sha":"1c4e504c3cbebf358a777c8e0bcf821be8f34d84"},{"path":"docs/evidence/offspring-observation-filter-aggregate-20261205.json","sha":"4139dac65592c69b58a9a18f3d944aae57103914"},{"path":"docs/evidence/jra-parent-block-aggregate-20261205.json","sha":"fa8b55be4c02039dee8d358ebce33065e5982d95"}];
const D=src.map(s=>{const b=fs.readFileSync(s.path);const sha=crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex');if(sha!==s.sha)throw Error('source blob mismatch '+s.path);return JSON.parse(b).result;});
for(const [name,svg] of Object.entries(renderAll(D))){
 const file='docs/manuscript/figures/'+name;
 if(process.argv.includes('--check')){if(fs.readFileSync(file,'utf8')!==svg)throw Error('figure mismatch '+name);}
 else fs.writeFileSync(file,svg);
}
console.log('S3/S4 exact regeneration and interval domain checks passed');
