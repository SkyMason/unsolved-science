"""Repeat-cell sensitivity of upper-ocean freshwater estimates from BGEP downcasts."""
import hashlib, io, json, math, re, zipfile
import numpy as np
import requests
YEARS=[2006,2012,2015,2018,2019]
HASHES={2006:"cfe3b8ca600995e1daf45d035ec644a06b7f4fe20a332ded670c2d9411e70b90",2012:"4494bc106d4bab9a7679c88aa2deac45eab3f1c9b78f43f4752566c34c88fd4f",2015:"2fe15f4ed41f3f5b4227c9018e9ac5336d6fd411cbecd8bbbfd394ec6d0f5372",2018:"ab3003531bd9196a815303557b01f6e5d163393718c057849473aca16cebcb59",2019:"da3e43239dcafcbbe3bcf4554482bc9d654ee5f39426055a8fd3af4f1562b193"}
def coord(header,which):
    m=re.search(r"(?:NMEA\s+)?"+which+r"\s*(?:=|:)\s*(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)\s*([NSEW])",header,re.I)
    if not m:return None
    return (float(m[1])+float(m[2])/60)*(-1 if m[3].upper() in "SW" else 1)
class Rejected(Exception): pass

def profile(text, require_222=True):
    if "*END*" not in text:raise Rejected("missing_header_end", "")
    header,body=text.split("*END*",1);lat,lon=coord(header,"Latitude"),coord(header,"Longitude")
    if lat is None or lon is None:raise Rejected("coordinate_not_parsed",str([lat,lon]))
    if not(72<=lat<78 and -156<=lon< -134):raise Rejected("outside",str([lat,lon]))
    channels={k.lower():int(i) for i,k in re.findall(r"#\s*name\s+(\d+)\s*=\s*([^:\s]+)\s*:",header,re.I)}
    p=next((channels[k] for k in ("prdm","prsm","pr") if k in channels),None)
    sal=next((channels[k] for k in ("sal00","sal0") if k in channels),None)
    if p is None or sal is None:raise Rejected("missing_channel",str(channels))
    use=(p,sal,channels["flag"]) if "flag" in channels else (p,sal)
    a=np.genfromtxt(io.StringIO(body.strip()),usecols=use,invalid_raise=False)
    if a.ndim!=2:raise Rejected("array_shape",str(a.shape))
    pre=(a.shape,a[0].tolist(),a[-1].tolist())
    if len(use)==3:
        if require_222:a=a[a[:,2]==222]
        a=a[:,:2]
    elif require_222:raise Rejected("no_archive_flag","")
    a=a[np.isfinite(a).all(axis=1)&(a[:,0]>=0)&(a[:,0]<300)&(a[:,1]>0)&(a[:,1]<42)]
    if len(a)<30:raise Rejected("too_few_good_upper_samples",repr((pre,len(a))))
    pressure=a[:,0];sn=math.sin(math.radians(lat))**2
    g=9.780318*(1+(0.0052788+0.0000236*sn)*sn)+1.092e-6*pressure
    depth=((((-1.82e-15*pressure+2.279e-10)*pressure-2.2512e-5)*pressure+9.72659)*pressure)/g
    ix=np.argsort(depth,kind="stable");d,idx=np.unique(depth[ix],return_index=True);vals=a[ix,1][idx]
    span=(float(d[0]),float(d[-1]),float(np.max(np.diff(d[:np.searchsorted(d,200)+1]),initial=0)))
    if d[0]>10 or d[-1]<200 or span[2]>15:raise Rejected("vertical_coverage",repr((pre,span)))
    surface=np.interp(np.arange(201),d,vals);fw=float(np.trapz((34.8-surface)/34.8,dx=1))
    return lat,lon,fw
def get_year(yr):
    month="05" if yr==2019 else "04"
    u=f"https://www2.whoi.edu/site/beaufortgyre/wp-content/uploads/sites/108/2020/{month}/LSSL_ctd{yr}.zip"
    r=requests.get(u,timeout=120);r.raise_for_status();digest=hashlib.sha256(r.content).hexdigest()
    if digest!=HASHES[yr]:raise ValueError("input changed "+str(yr))
    z=zipfile.ZipFile(io.BytesIO(r.content))
    ns=[n for n in z.namelist() if n.lower().endswith(".cnv") and n.split("/")[-1].lower().startswith("d") and "__MACOSX" not in n]
    if any("1db_down/" in n.lower() for n in ns):ns=[n for n in ns if "1db_down/" in n.lower()]
    cells={};stations=[];unfiltered={};excluded={};examples={}
    notes=[n for n in z.namelist() if re.search(r"read.?me|flag|quality",n,re.I) and not n.endswith("/") and "__MACOSX" not in n]
    source_notes={n:z.read(n)[:30000].decode("latin1",errors="replace") for n in notes if z.getinfo(n).file_size<250000 and re.search(r"\\.(?:txt|asc|md)$",n,re.I)}
    for n in sorted(ns):
        text=z.read(n).decode("latin1")
        try:
            a,b,f=profile(text,False);unfiltered.setdefault((math.floor(a)+0.5,2*math.floor(b/2)+1),[]).append(f)
        except Rejected:pass
        try:item=profile(text)
        except Rejected as e:
            k,val=e.args;excluded[k]=excluded.get(k,0)+1;examples.setdefault(k,[])
            if len(examples[k])<2:examples[k].append([n,val]);
            continue
        lat,lon,fw=item;key=(math.floor(lat)+0.5,2*math.floor(lon/2)+1)
        cells.setdefault(key,[]).append(fw);stations.append({"cast":n,"latitude":round(lat,5),"longitude":round(lon,5),"upper200mFreshwaterM":round(fw,6)})
    return {k:float(np.mean(v)) for k,v in cells.items()}, {k:float(np.mean(v)) for k,v in unfiltered.items()}, {"archiveNotes":notes,"flagDocumentation":[line.strip()[:250] for txt in source_notes.values() for line in txt.splitlines() if any(t in line.lower() for t in ("flag","quality","acceptable","222","662"))][:16],"year":yr,"source":u,"sha256":digest,"filesRead":len(ns),"retainedCasts":len(stations),"excluded":excluded,"examples":examples,"cells":len(cells),"casts":stations}
def distance(a,b):
    y,x=map(math.radians,a);v,u=map(math.radians,b)
    h=math.sin((v-y)/2)**2+math.cos(y)*math.cos(v)*math.sin((u-x)/2)**2
    return 6371.0088*2*math.asin(min(1,math.sqrt(h)))
def interpolate(pos,values):
    pts=sorted((distance(pos,k),k) for k in values)[:3]
    if pts[0][0]<1e-9:return values[pts[0][1]]
    w=np.array([1/d**2 for d,k in pts]);return float(np.average([values[k] for d,k in pts],weights=w))
def common_grid(years,data):
    repeated=set.intersection(*(set(data[y]) for y in years))
    if len(repeated)<3:return {"years":years,"repeatCells":sorted(repeated),"status":"insufficient exact overlap"}
    grid=[(float(a),float(b)) for a in np.arange(72.5,78,1) for b in range(-155,-133,2) if min(distance((a,b),k) for k in repeated)<=125]
    if len(grid)<4:raise ValueError("insufficient supported grid")
    weights=[math.cos(math.radians(p[0])) for p in grid];annual=[]
    for y in years:
        ref={k:data[y][k] for k in repeated}
        full=np.average([interpolate(p,data[y]) for p in grid],weights=weights)
        repeat=np.average([interpolate(p,ref) for p in grid],weights=weights)
        annual.append({"year":y,"allM":round(float(full),6),"repeatM":round(float(repeat),6),"differenceM":round(float(repeat-full),6)})
    x=np.array(years,dtype=float);x-=x.mean()
    def slope(col):return round(float(np.dot(x,[a[col] for a in annual])/np.dot(x,x)),7)
    return {"years":years,"repeatCells":sorted(repeated),"grid":grid,"annual":annual,"allMPerYear":slope("allM"),"repeatMPerYear":slope("repeatM")}
def neighborhood(years,profiles,radius):
    # Fixed stations are represented by reference grid centers. Match the nearest
    # cast at most radius km away for every survey, then retain common centers.
    nodes=[(float(lat),float(lon)) for lat in np.arange(72.5,78,1) for lon in range(-155,-133,2)]
    records={y:{} for y in years};allvalues={y:{} for y in years}
    for y in years:
        casts=profiles[y]
        for p in nodes:
            neighbors=sorted((distance(p,(v["latitude"],v["longitude"])),v["cast"],v["upper200mFreshwaterM"]) for v in casts)
            if neighbors and neighbors[0][0]<=radius:records[y][p]=neighbors[0]
        for v in casts:
            a=(v["latitude"],v["longitude"]);allvalues[y].setdefault(a,[]).append(v["upper200mFreshwaterM"])
        allvalues[y]={p:float(np.mean(v)) for p,v in allvalues[y].items()}
    common=[p for p in nodes if all(p in records[y] for y in years)]
    if len(common)<3:return {"radiusKm":radius,"years":years,"matchedCenters":common,"status":"insufficient proximity overlap"}
    # Each center is the fixed reference for one matched station in each year.
    # Use the actual cast coordinates in both designs, merge shared cast IDs.
    annual=[];weights=[math.cos(math.radians(p[0])) for p in common]
    for y in years:
        keep={records[y][p][1] for p in common}
        observed={(v["latitude"],v["longitude"]):allvalues[y][(v["latitude"],v["longitude"])] for v in profiles[y] if v["cast"] in keep}
        if len(observed)<3:return {"radiusKm":radius,"years":years,"matchedCenters":common,"status":"fewer than three unique casts"}
        each=[interpolate(p,allvalues[y]) for p in common];repeat=[interpolate(p,observed) for p in common]
        full=float(np.average(each,weights=weights));limited=float(np.average(repeat,weights=weights))
        annual.append({"year":y,"uniqueRepeatCasts":len(keep),"allM":round(full,6),"repeatM":round(limited,6),"repeatMinusAllM":round(limited-full,6)})
    x=np.array(years,dtype=float);x-=x.mean()
    slope=lambda k:round(float(np.dot(x,[v[k] for v in annual])/np.dot(x,x)),7)
    return {"radiusKm":radius,"years":years,"matchedCenters":common,"annual":annual,"allMPerYear":slope("allM"),"repeatMPerYear":slope("repeatM")}
def main():
    data={};unfiltered={};provenance=[]
    for yr in YEARS:
        data[yr],unfiltered[yr],md=get_year(yr);provenance.append(md)
    profiles={v["year"]:v["casts"] for v in provenance}
    out={"sources":provenance,"allYears":common_grid(YEARS,data),"fourLaterSurveys":common_grid(YEARS[1:],data),"allFlagsExactCellSensitivity":common_grid(YEARS,unfiltered),"neighborhood":[neighborhood(ys,profiles,rr) for ys in (YEARS,YEARS[1:]) for rr in (30,50,75)]}
    if not any("annual" in z for z in [out["allYears"],out["fourLaterSurveys"]]+out["neighborhood"]):raise ValueError("no matched survey design with sufficient spatial support: "+str([(p["year"],p["retainedCasts"],p["excluded"]) for p in provenance]))
    print(json.dumps(out,indent=2,allow_nan=False))
if __name__=="__main__":main()
