"""Check one candidate exactly as an upstream PR, then replay its evidence."""
import json,os,pathlib,subprocess,sys,tempfile,urllib.request
P=pathlib.Path
problem=os.environ["PROBLEM"]
base=os.environ["BASE_SHA"]
prefix=P("submissions/solutions")/problem
files=subprocess.check_output(["git","diff","--name-only",base,"HEAD"],text=True).splitlines()
assert files and all(p.startswith(prefix.as_posix()+"/") for p in files),files
records=[P(p) for p in files if P(p).parent==prefix and p.endswith(".json")]
assert len(records)==1
record=records[0];sub=json.loads(record.read_text());assert sub["problem_id"]==problem and sub["github_handle"]=="SkyMason"
a=prefix/P(sub["artifact_file"]).parent
subprocess.run([sys.executable,"tools/unsolved.py","check",str(record)],check=True)
subprocess.run([sys.executable,"scripts/verify_submissions.py","--base",base,"--pr-author","SkyMason"],check=True)
expected=json.loads((a/"results.json").read_text())
def run(*cmd):
    got=subprocess.check_output(list(cmd),cwd=a,text=True)
    actual=json.loads(got)
    if actual!=expected:
        raise ValueError("Replayed JSON differs from results.json")
    print("Full analysis reproduces results.json")
if (a/"audit.py").exists():
    subprocess.run([sys.executable,"audit.py"],cwd=a,check=True)
if (a/"replay.cjs").exists():
    if problem=="PHYS-21197":
        import re
        u=re.search(r"const sourceUrl = '([^']+)'",(a/"replay.cjs").read_text())[1]
        with tempfile.TemporaryDirectory() as td:
            f=P(td)/"weather.csv";urllib.request.urlretrieve(u,f)
            run("node","replay.cjs",str(f));subprocess.run([sys.executable,"independent.py",str(f)],cwd=a,check=True)
    else:run("node","replay.cjs")
elif problem in {"PHYS-10060","PHYS-21317","PHYS-21258","FORM-21492"}:
    run(sys.executable,"replay.py")
else:
    assert (a/"audit.py").exists()
