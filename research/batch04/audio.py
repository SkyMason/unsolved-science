"""Equal loss fractions with isolated or four-packet losses on real challenge speech."""
import hashlib, importlib.util, io, json, os, pathlib, random, tempfile, zipfile
import numpy as np
import requests
import soundfile as sf
from scipy.signal import resample_poly
URL="https://crowdsourcedatapub.blob.core.windows.net/crowdsource-data/plc_challenge_data_downloads/plc2024/plcchallenge24_val_v2.zip"
REV="5b7a2ac2a2cde86f9ad1957985f33fe4a5803a3d"
BLOBS={"plc_mos.py":"a12d4aeb5548ffc02e29834d601f38cf4fc884bc","models/plcmos_v2.onnx":"744a68a19ba68d4b477dc1a9a4b7e18b10804c88"}
def estimator(root):
    for path,sha in BLOBS.items():
        r=requests.get("https://raw.githubusercontent.com/microsoft/PLC-Challenge/"+REV+"/PLCMOS/"+path,timeout=75);r.raise_for_status()
        buf=r.content;git=hashlib.sha1(("blob "+str(len(buf))+"\0").encode()+buf).hexdigest()
        if git!=sha:raise ValueError("unexpected metric input "+path)
        dst=root/path;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(buf)
    spec=importlib.util.spec_from_file_location("official_plcmos",root/"plc_mos.py");mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod.PLCMOSEstimator(model_version=2,embed_rounds=15)
def masks(seed):
    rng=random.Random(seed);iso=[];burst=[]
    for block in range(8):
        anchor=40*block
        iso.extend(anchor+10*j+rng.randrange(2,8) for j in range(4))
        b=anchor+rng.randrange(2,35);burst.extend(range(b,b+4))
    assert len(set(iso))==len(set(burst))==32 and max(iso+burst)<320
    assert all(y>x+1 for x,y in zip(iso,iso[1:]))
    return {"isolated":iso,"burst":burst}
def main():
    with tempfile.TemporaryDirectory() as folder:
        root=pathlib.Path(folder);metric=estimator(root);archive_hash=hashlib.sha256();download=root/"validation.zip"
        with requests.get(URL,stream=True,timeout=180) as r:
            r.raise_for_status()
            with download.open("wb") as f:
                for chunk in r.iter_content(1048576):archive_hash.update(chunk);f.write(chunk)
        z=zipfile.ZipFile(download)
        names=[n for n in z.namelist() if "/val_clean/" in n and n.lower().endswith(".wav")]
        ordered=sorted(names,key=lambda n:hashlib.sha256(("batch04-v1|"+n).encode()).digest())
        rows=[];excluded=[]
        for n in ordered:
            raw=z.read(n);x,rate=sf.read(io.BytesIO(raw),dtype="float64",always_2d=True)
            if rate!=48000:raise ValueError("unexpected challenge sampling rate")
            if len(x)<320*960:excluded.append(n);continue
            # The public metric takes 16 kHz. Downmix first, then resample.
            sig=resample_poly(x[:320*960].mean(axis=1),1,3).reshape(320,320)
            nseed=int(hashlib.sha256(("mask-v1|"+n).encode()).hexdigest()[:16],16);conditions={}
            for pattern,indices in masks(nseed).items():
                idx=set(indices);zero=sig.copy();repeat=sig.copy();zero[indices]=0
                for i in indices:repeat[i]=repeat[i-1]
                scores={}
                for meth,a in [("zero",zero),("repeat",repeat)]:
                    mos=float(metric.run(a.reshape(-1).astype(np.float32),16000))
                    if not np.isfinite(mos):raise ValueError("nonfinite PLCMOS")
                    scores[meth]={"plcmos":round(mos,6),"lostFrameMSE":round(float(np.mean((a[indices]-sig[indices])**2)),10)}
                conditions[pattern]={"lostIndices":indices,"scores":scores}
            rows.append({"file":n,"sourceSHA256":hashlib.sha256(raw).hexdigest(),"seed":str(nseed),"conditions":conditions})
            if len(rows)==32:break
        if len(rows)!=32:raise ValueError("too few clean files")
        stats={}
        for p in ["isolated","burst"]:
            d=np.array([v["conditions"][p]["scores"]["repeat"]["plcmos"]-v["conditions"][p]["scores"]["zero"]["plcmos"] for v in rows])
            stats[p]={"meanRepeatMinusZero":round(float(np.mean(d)),6),"medianRepeatMinusZero":round(float(np.median(d)),6),"repeatWins":int(np.sum(d>0)),"ties":int(np.sum(d==0))}
        def sign(r,p):
            a=r["conditions"][p]["scores"];return int(np.sign(a["repeat"]["plcmos"]-a["zero"]["plcmos"]))
        flips=sum(sign(r,"isolated")*sign(r,"burst")<0 for r in rows)
        print(json.dumps({"source":URL,"archiveSHA256":archive_hash.hexdigest(),"availableCleanFiles":len(names),"excludedShortBeforeQuota":excluded,"metricRevision":REV,"metricBlobs":BLOBS,"clips":len(rows),"packetsPerClip":320,"lostPackets":32,"stats":stats,"strictRankingFlips":flips,"cases":rows},indent=2,allow_nan=False))
if __name__=="__main__":main()
