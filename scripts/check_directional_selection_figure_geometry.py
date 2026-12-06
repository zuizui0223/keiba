#!/usr/bin/env python3
"""Validate SVG geometry and interval semantics, not merely XML syntax."""
import math,re
from pathlib import Path
from xml.etree import ElementTree as E
NS="{http://www.w3.org/2000/svg}"
EXPECTED={"fig1-historical":0,"fig2-environment":0,"fig3-sorting":6,"fig4-continuity":10,"fig5-lineage":3,"fig6-neutral":0}
def numeric(n,key):
    x=float(n.attrib[key])
    assert math.isfinite(x),(n.tag,key)
    return x
def check(p):
    r=E.parse(p).getroot()
    w,h=float(r.attrib["width"]),float(r.attrib["height"])
    count=0
    for t in r.iter(NS+"line"):
        x1,y1,x2,y2=[numeric(t,k) for k in ("x1","y1","x2","y2")]
        assert 0<=x1<=w and 0<=x2<=w and 0<=y1<=h and 0<=y2<=h,(p.name,t.attrib)
        assert re.fullmatch(r"#[0-9a-fA-F]{6}",t.attrib["stroke"]),(p.name,t.attrib)
        assert numeric(t,"stroke-width")>0
        if t.attrib["stroke"]=="#b5c1c8":
            count+=1
            assert y1==y2 and x1<=x2 and numeric(t,"stroke-width")==5,(p.name,t.attrib)
    for t in r.iter(NS+"circle"):
        x,y,rad=[numeric(t,k) for k in ("cx","cy","r")]
        assert rad>0 and 0<=x<=w and 0<=y<=h,(p.name,t.attrib)
    assert count==EXPECTED[p.stem],(p.name,count)
    print(p.name, "numeric line geometry valid; interval bars:",count)
def main():
    paths=sorted(Path("docs/manuscript/figures").glob("fig*.svg"))
    assert {p.stem for p in paths}==set(EXPECTED)
    for p in paths:check(p)
if __name__=="__main__":main()
