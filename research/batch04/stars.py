"""APOKASC-3 Table 4, recommended unambiguous ages and age-error selection."""
import csv,hashlib,io,json,math,sys
import numpy as np
import requests
URL="https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
COLS=["KIC","AgeCat","[Fe/H]","AgeRGB","E_AgeRGB","e_AgeRGB","AgeRC","E_AgeRC","e_AgeRC"]
PARAM={"-source":"J/ApJS/276/69/table4","-out":",".join(COLS),"-out.max":"unlimited","-sort":"KIC"}
def load():
    if len(sys.argv)>1: t=open(sys.argv[1],encoding="utf8").read()
    else:
        r=requests.get(URL,params=PARAM,timeout=100);r.raise_for_status();t=r.text
    lines=[z for z in t.splitlines() if z.strip() and not z.startswith("#")]
    reader=csv.DictReader(lines,delimiter="\t");raw=[]
    for row in reader:
        if not (row.get("KIC") or "").strip().isdigit():continue
        raw.append([row[k].strip() for k in COLS])
    raw.sort(key=lambda a:int(a[0]))
    if len(raw)!=15808 or len({r[0] for r in raw})!=15808:raise ValueError("partial or duplicate source "+str(len(raw)))
    digest=hashlib.sha256(("\n".join("\t".join(r) for r in raw)+"\n").encode()).hexdigest()
    return raw,digest
def main():
    raw,digest=load();points=[];ex={}
    def exclude(k):ex[k]=ex.get(k,0)+1
    for a in raw:
        r=dict(zip(COLS,a));stage=r["AgeCat"]
        if stage not in ("RGB","RC"):exclude("ambiguous_or_other_recommended_stage");continue
        try:age,hi,lo,fe=map(float,[r["Age"+stage],r["E_Age"+stage],r["e_Age"+stage],r["[Fe/H]"]])
        except ValueError:exclude("missing");continue
        if not all(map(math.isfinite,[age,hi,lo,fe])) or not(0<age<14 and hi>0 and lo<0):exclude("age_or_error_range");continue
        points.append((age,max(hi,-lo)/age,fe,stage))
    out=[]
    for low in range(0,14,2):
        for group in ("all","RGB","RC"):
            per={}
            for label,limit in [("eligible",float("inf")),("30pct",.30),("20pct",.20),("10pct",.10)]:
                f=[x[2] for x in points if low<=x[0]<low+2 and x[1]<=limit and (group=="all" or x[3]==group)]
                if f:
                    q=np.quantile(f,[.25,.5,.75],method="linear");per[label]={"n":len(f),"q25":round(float(q[0]),6),"median":round(float(q[1]),6),"q75":round(float(q[2]),6),"iqr":round(float(q[2]-q[0]),6)}
                else:per[label]={"n":0,"iqr":None}
            out.append({"ageFrom":low,"ageToExclusive":low+2,"stage":group,"cuts":per})
    winners=[r for r in out if r["stage"]=="all" and r["cuts"]["10pct"]["n"]>=20]
    pick=max(winners,key=lambda r:abs(r["cuts"]["10pct"]["iqr"]-r["cuts"]["eligible"]["iqr"]))
    print(json.dumps({"catalog":"J/ApJS/276/69/table4","source":URL,"params":PARAM,"canonicalColumns":COLS,"canonicalSHA256":digest,"catalogRows":len(raw),"exclusions":ex,"eligible":len(points),"bins":out,"largest10pctShift":{"ageFrom":pick["ageFrom"],"ageToExclusive":pick["ageToExclusive"],"base":pick["cuts"]["eligible"],"strict":pick["cuts"]["10pct"]}},indent=2,allow_nan=False))
if __name__=="__main__":main()
