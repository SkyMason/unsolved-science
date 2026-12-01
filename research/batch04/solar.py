"""GOES-16 science-quality XRS-B. Compare sixty UTC phases in archived flare windows."""
from collections import Counter,defaultdict
from datetime import datetime,timedelta,timezone
import hashlib,json
import netCDF4,numpy as np,requests
BASE="https://data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes/goes16/l2/data/"
EPOCH=datetime(2000,1,1,12,tzinfo=timezone.utc)
FIRST=datetime(2024,5,6,tzinfo=timezone.utc);DAYS=7
def get(prod,day):
    name="sci_"+prod+"_g16_d"+day.strftime("%Y%m%d")+"_v2-2-2.nc"
    url=BASE+prod+"_science/"+day.strftime("%Y/%m/")+name
    r=requests.get(url,timeout=120);r.raise_for_status()
    return netCDF4.Dataset("input",memory=r.content),{"source":url,"sha256":hashlib.sha256(r.content).hexdigest()}
def main():
    base=int((FIRST-EPOCH).total_seconds());data=np.full(86400*DAYS,np.nan);events=defaultdict(lambda:defaultdict(list));inputs=[];clocks=[]
    for d in range(DAYS):
        day=FIRST+timedelta(days=d);f,source=get("xrsf-l2-flx1s",day);inputs.append(source)
        times=np.asarray(f["time"][:],dtype=float);slots=np.floor(times).astype(np.int64)-base
        if len(times)!=86400 or np.any(np.diff(times)<=0) or abs(times[0]-(base+d*86400))>2:raise ValueError("unexpected time coverage")
        clocks.append({"date":day.date().isoformat(),"firstOffsetSeconds":round(float(times[0]-base-d*86400),5),"lastOffsetSeconds":round(float(times[-1]-base-d*86400-86399),5),"distinctSeconds":int(len(np.unique(slots)))})
        flux=np.ma.filled(f["xrsb_flux"][:].astype(float),np.nan);flags=np.ma.filled(f["xrsb_flags"][:],255)
        ok=(flags==0)&np.isfinite(flux)&(flux>0)&(slots>=0)&(slots<len(data));counts=np.bincount(slots[ok],minlength=len(data));sums=np.bincount(slots[ok],weights=flux[ok],minlength=len(data));has=counts>0;data[has]=sums[has]/counts[has];f.close()
        h,source=get("xrsf-l2-flsum",day);inputs.append(source)
        for ident,t,status in zip(h["flare_id"][:],h["time"][:],h["status"][:]):
            kind=status.decode() if isinstance(status,bytes) else str(status)
            events[int(ident)][kind.strip()].append(int(round(float(t)))-base)
        h.close()
    rows=[];skipped=Counter()
    for ident,rec in sorted(events.items()):
        if not all(k in rec for k in ("EVENT_START","EVENT_PEAK","EVENT_END")):skipped["missing_catalog_start_peak_or_end"]+=1;continue
        a=min(rec["EVENT_START"]);b=max(rec["EVENT_END"])+1
        if a<0 or b>len(data) or b-a<120:skipped["window_edge_or_under_two_minutes"]+=1;continue
        y=data[a:b]
        finite=np.isfinite(y)
        if finite.mean()<0.98:skipped["less_than_98pct_window_coverage"]+=1;continue
        c=np.r_[0.,np.cumsum(np.nan_to_num(y),dtype=np.float64)];cn=np.r_[0,np.cumsum(finite,dtype=np.int64)]
        sums=c[60:]-c[:-60];counts=cn[60:]-cn[:-60];av=np.divide(sums,counts,out=np.full(len(sums),np.nan),where=counts>=58)
        if any(not np.isfinite(av[(ph-a)%60::60]).any() for ph in range(60)):skipped["missing_qualified_phase"]+=1;continue
        peaks=[float(np.nanmax(av[(phase-a)%60::60])) for phase in range(60)]
        o=(-a)%60;z=y[o:o+60*((len(y)-o)//60)].reshape(-1,60);z=z[np.isfinite(z).sum(axis=1)>=58]
        if not np.isclose(np.nanmax(np.nanmean(z,axis=1)),peaks[0],rtol=1e-10,atol=1e-17):raise ValueError("phase-zero disagreement")
        hi,lo=max(peaks),min(peaks);raw=float(np.nanmax(y))
        rows.append({"id":ident,"startUTC":(FIRST+timedelta(seconds=a)).isoformat(),"durationMinutes":(b-a-1)/60,"completeWindow":bool(finite.all()),"oneSecondPeak":raw,"phase0Peak":peaks[0],"highestPhasePeak":hi,"lowestPhasePeak":lo,"phaseRangePct":round(100*(hi-lo)/hi,7),"bestMinuteSuppressionPct":round(100*(1-hi/raw),7),"highestPhase":int(np.argmax(peaks)),"lowestPhase":int(np.argmin(peaks))})
    def stats(r):
        return {"n":len(r),"medianPhaseRangePct":round(float(np.median([v["phaseRangePct"] for v in r])),7),"medianSuppressionPct":round(float(np.median([v["bestMinuteSuppressionPct"] for v in r])),7),"maxPhaseRangePct":max(v["phaseRangePct"] for v in r)}
    short=[r for r in rows if r["durationMinutes"]<20];long=[r for r in rows if r["durationMinutes"]>=20]
    if not short or not long:raise ValueError("empty duration group: "+str((len(short),len(long),dict(skipped),[list(v) for v in list(events.values())[:3]])))
    print(json.dumps({"sources":inputs,"sampleClock":clocks,"recordStatusCounts":dict(Counter(k for e in events.values() for k in e)),"listedIDs":len(events),"excluded":dict(skipped),"all":stats(rows),"completeWindowsOnly":stats([r for r in rows if r["completeWindow"]]) if any(r["completeWindow"] for r in rows) else None,"under20min":stats(short),"atLeast20min":stats(long),"events":rows},indent=2,allow_nan=False))
if __name__=="__main__":main()
