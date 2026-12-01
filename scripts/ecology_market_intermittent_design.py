import hashlib,io,csv,json,sys,urllib.request
from collections import Counter
from pathlib import Path
from pypdf import PdfReader
def get(i,h):
    b=urllib.request.urlopen(urllib.request.Request("https://dataverse.harvard.edu/api/access/datafile/"+str(i)+"?format=original",headers={"User-Agent":"ResearchReplication/1.0"}),timeout=60).read()
    if hashlib.sha256(b).hexdigest()!=h:raise ValueError("HOLD_SHA256")
    return b
doc=get(3201484,"cf1d66d308c0406e21b638733dcddc39e4324240014453609160e467f4459fc3")
print("CODEBOOK_BEGIN")
for page in PdfReader(io.BytesIO(doc)).pages:print(page.extract_text())
print("CODEBOOK_END")
b=get(3202088,"6ab6d67ba7b64b4a46760cee3217001830e6888ab1ee8504976596915937f69f")
r=list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
if len(r)!=26214:
    r=list(csv.DictReader(io.StringIO(b.decode("utf-8-sig")),delimiter="\t"))
if len(r)!=26214:raise ValueError("ROW_COUNT")
# Design/coverage only; no performance values.
keys=["fullTreatment","round","problem","problem_order"]
out={k:dict(Counter(x[k] for x in r)) for k in keys}
out["groups"]=len({x["group"] for x in r});out["people"]=len({(x["group"],x["person"]) for x in r});out["group_problem_round_size"]=dict(Counter(Counter((x["group"],x["problem"],x["round"]) for x in r).values()))
out["missing"]={k:sum(x[k].strip() in ("","NA","NaN") for x in r) for k in ("actual_distance","optimum_diff","sol_paircount","group","person")}
print("DESIGN_SCHEMA "+json.dumps(out))
