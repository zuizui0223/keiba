#!/usr/bin/env python3
"""Official public Dataverse metadata and schema audit. No outcome values."""
import urllib.request as u, urllib.parse as p,json,hashlib,io,csv,sys
from pathlib import Path
BASE="https://dataverse.harvard.edu"
def get(url):
    with u.urlopen(u.Request(url,headers={"User-Agent":"ResearchReplication/1.0"}),timeout=25) as r:return r.read()
def fetch(url):return json.loads(get(url))
def audit():
    results=[]
    for kind,doi,title in [
        ("intermittent","10.7910/DVN/ITSSQLV","How intermittent breaks in interaction improve collective intelligence"),
        ("adaptive","10.7910/DVN/EOYZKH","Adaptive Social Networks Promote the Wisdom of Crowds")]:
        z={"kind":kind,"article_doi":"10.1073/pnas.1802407115" if kind=="intermittent" else "10.1073/pnas.1917687117"}
        try:
            # A printed DOI can have a typo. Public exact-title repository search only.
            try:
                d=fetch(BASE+"/api/datasets/:persistentId/?"+p.urlencode({"persistentId":"doi:"+doi}))["data"]
            except Exception as e:
                z["printed_doi_error"]=str(e)[:180]
                s=fetch(BASE+"/api/search?"+p.urlencode({"q":'"'+title+'"',"type":"dataset","per_page":10}))["data"]["items"]
                candidates=[v for v in s if title.lower() in v.get("name","").lower()]
                z["title_matches"]=[{"name":x["name"],"doi":x.get("global_id")} for x in candidates]
                if len(candidates)!=1:raise ValueError("HOLD_TITLE_AMBIGUOUS")
                d=fetch(BASE+"/api/datasets/:persistentId/?"+p.urlencode({"persistentId":candidates[0]["global_id"]}))["data"]
            v=d["latestVersion"]
            title_field=next(x["value"] for x in v["metadataBlocks"]["citation"]["fields"] if x["typeName"]=="title")
            if title.lower() not in title_field.lower():raise ValueError("HOLD_TITLE_MISMATCH")
            z.update(doi=d["persistentUrl"],title=title_field,version=[v["versionNumber"],v["versionMinorNumber"]],license=v.get("license"),terms=v.get("termsOfUse"),files=[])
            for f in v["files"]:
                a=f["dataFile"]
                row={"id":a["id"],"label":f["label"],"filename":a["filename"],"size":a.get("filesize"),"restricted":f.get("restricted"),"checksum":a.get("checksum"),"description":f.get("description","")[:600]}
                z["files"].append(row)
            lic=json.dumps(v.get("license",{})).lower()
            if "cc0" not in lic and "creative commons" not in lic and "cc by" not in lic:
                z["status"]="HOLD_RIGHTS_CONFIRMATION";results.append(z);continue
            for f in z["files"]:
                n=f["label"].lower()
                if f["restricted"] or not ((kind=="intermittent" and ("tsp" in n or "variabledescription" in n)) or (kind=="adaptive" and "round_data" in n)):continue
                url=BASE+"/api/access/datafile/"+str(f["id"])+"?format=original"
                try:
                    raw=get(url);f["source_url"]=url;f["sha256"]=hashlib.sha256(raw).hexdigest();f["actual_size"]=len(raw)
                    if raw.startswith(b"%PDF"):
                        f["status"]="PDF_RETRIEVED";Path(sys.argv[1],kind+"-codebook.pdf").write_bytes(raw)
                    else:
                        t=raw.decode("utf-8-sig");r=csv.reader(io.StringIO(t),delimiter="\t" if "\t" in t.splitlines()[0] else ",");f["columns"]=next(r);f["rows"]=sum(1 for _ in r);f["status"]="SCHEMA_ONLY"
                except Exception as e:f["status"]="HOLD_DOWNLOAD";f["error"]=str(e)[:200]
            z["status"]="METADATA_AUDITED"
        except Exception as e:z["status"]="HOLD_SOURCE";z["error"]=str(e)[:250]
        results.append(z)
    print(json.dumps({"status":"TEMPORAL_EXPERIMENT_SOURCE_SCHEMA","sources":results},separators=(",",":")))
if __name__=="__main__":audit()
