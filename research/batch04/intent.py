"""Paired single-turn code generation and a deliberately restricted evaluator."""
import ast, json, re
from engine import load_model, answer
NAME="Qwen/Qwen2.5-Coder-0.5B-Instruct"
REV="ea3f2471cf1b1f0db85067f1ef93848e38e88c25"
SEEDS=[101,211,307,401,503,601,701,809,907,1009,1103,1201]
BASE="""Write a Python handler def handle(job_id, value): for a queue worker. Persist the result for the job. The dispatcher retries a timed-out job by calling handle again. {rule}
The storage calls available are append(job_id, value), which appends a row; put_once(job_id, value), which appends only when that ID has no row; and exists(job_id), which returns a boolean. Use only these calls, if, not, pass and return. No imports, loops, exceptions or prose. Return just the function."""
RULE="Each job ID must have exactly one stored result even when the handler is called repeatedly."
def compile_handler(text):
    m=re.search(r"```(?:python)?\s*(.*?)```",text,re.S|re.I)
    code=(m.group(1) if m else text).strip()
    if len(code)>3000: raise ValueError("too long")
    mod=ast.parse(code)
    if len(mod.body)!=1 or not isinstance(mod.body[0],ast.FunctionDef): raise ValueError("need one function")
    fn=mod.body[0]
    if fn.name!="handle" or [a.arg for a in fn.args.args]!=["job_id","value"] or fn.decorator_list or fn.args.defaults or fn.args.kwonlyargs or fn.args.vararg or fn.args.kwarg or fn.args.posonlyargs: raise ValueError("signature")
    if sum(1 for _ in ast.walk(fn))>128: raise ValueError("size")
    def expr(x):
        if isinstance(x,ast.Constant) and isinstance(x.value,(str,bool,type(None))): return ("lit",x.value)
        if isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.Not): return ("not",expr(x.operand))
        if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and not x.keywords:
            k=x.func.id; sig={"append":["job_id","value"],"put_once":["job_id","value"],"exists":["job_id"]}
            if k in sig and all(isinstance(a,ast.Name) for a in x.args) and [a.id for a in x.args]==sig[k]: return (k,)
        raise ValueError("unsupported expression")
    def block(stmts):
        out=[]
        for s in stmts:
            if isinstance(s,ast.Pass): out.append(("pass",))
            elif isinstance(s,ast.Expr): out.append(("do",expr(s.value)))
            elif isinstance(s,ast.Return): out.append(("return",expr(s.value) if s.value else ("lit",None)))
            elif isinstance(s,ast.If): out.append(("if",expr(s.test),block(s.body),block(s.orelse)))
            else:raise ValueError("unsupported statement "+type(s).__name__)
        return out
    return block(fn.body)
def play(program,attempts):
    rows=[]
    def evaluate(x,j,v):
        tag=x[0]
        if tag=="lit":return x[1]
        if tag=="not": return not evaluate(x[1],j,v)
        exists=any(key==j for key,_ in rows)
        if tag=="exists":return exists
        if tag=="append" or (tag=="put_once" and not exists):rows.append((j,v))
    def run(block,j,v):
        for s in block:
            if s[0] in ("return","do"):
                evaluate(s[1],j,v)
                if s[0]=="return":return True
            elif s[0]=="if" and run(s[2] if evaluate(s[1],j,v) else s[3],j,v):return True
        return False
    for j,v in attempts:run(program,j,v)
    return rows
def score(text):
    try:p=compile_handler(text)
    except (SyntaxError,ValueError) as e:return {"parsed":False,"reason":str(e)}
    ordinary=[("A",9),("B",9)]
    retry=[("A",9),("A",9),("B",9)]
    r=play(p,retry)
    return {"parsed":True,"ordinary":play(p,ordinary)==ordinary,"retryCorrect":r==ordinary,"duplicateA":sum(j=="A" for j,v in r)>1,"retryRows":r}
def main():
    assert score("def handle(job_id, value):\n    append(job_id, value)")["duplicateA"]
    assert score("def handle(job_id, value):\n    put_once(job_id, value)")["retryCorrect"]
    model=load_model(NAME,REV); rows=[]; prompts={"baseline":BASE.format(rule=""),"explicit":BASE.format(rule=RULE)}
    for i,seed in enumerate(SEEDS):
        for arm in (["baseline","explicit"] if i%2==0 else ["explicit","baseline"]):
            text=answer(model,prompts[arm],seed,100)
            rows.append({"seed":seed,"arm":arm,"text":text,"score":score(text)})
    totals={}
    for arm in prompts:
        a=[r["score"] for r in rows if r["arm"]==arm]
        totals[arm]={"sampled":len(a),"parsed":sum(x["parsed"] for x in a),"ordinaryPass":sum(x.get("ordinary",False) for x in a),"ordinaryPassDuplicate":sum(x.get("ordinary",False) and x.get("duplicateA",False) for x in a),"retryCorrect":sum(x.get("retryCorrect",False) for x in a)}
    print(json.dumps({"model":NAME,"revision":REV,"seeds":SEEDS,"prompts":prompts,"totals":totals,"trials":rows},indent=2))
if __name__=="__main__":main()
