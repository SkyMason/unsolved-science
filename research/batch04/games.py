"""Paired deterministic text navigation with shortest-path oracle and game transcripts."""
import json,re,random
from collections import deque
from engine import load_model,answer
NAME="Qwen/Qwen2.5-0.5B-Instruct"
REV="7ae557604adf67be50417f59c2c2f167def9a775"
ROUTE_SEEDS=[23,37,47,61,73,89,101,113]
A=["Tower","Hall","Garden","Harbor","Court","Lodge","Cellar","Market","Chapel"]
B=["Ravu","Deki","Vomu","Liru","Nefa","Tobu","Hami","Soru","Benu"]
DIR={"north":(0,-1),"east":(1,0),"south":(0,1),"west":(-1,0)}
def layout(seed):
    rng=random.Random(seed); vertices=list(range(9)); rng.shuffle(vertices)
    adj=[{} for _ in vertices]; pos={v:(v%3,v//3) for v in vertices}
    def options(v):
        return [(d,y*3+x) for d,(dx,dy) in DIR.items() for x,y in [(pos[v][0]+dx,pos[v][1]+dy)] if 0<=x<3 and 0<=y<3]
    seen={vertices[0]}; stack=[vertices[0]]
    while stack:
        v=stack[-1]; moves=[(d,w) for d,w in options(v) if w not in seen]
        if not moves:stack.pop();continue
        d,w=rng.choice(moves);reverse=next(z for z,p in options(w) if p==v)
        adj[v][d]=w;adj[w][reverse]=v;seen.add(w);stack.append(w)
    pairs=[]
    for start in range(9):
        distances={start:0};q=deque([start])
        while q:
            v=q.popleft()
            for w in adj[v].values():
                if w not in distances:distances[w]=distances[v]+1;q.append(w)
        pairs.extend((start,g,n) for g,n in distances.items() if 3<=n<=5)
    start,goal,opt=rng.choice(pairs)
    order=list(range(9));rng.shuffle(order)
    return adj,start,goal,opt,order
def play(model,adj,start,goal,opt,order,labels):
    names=[labels[i] for i in order]
    chart="\n".join(names[v]+": "+", ".join(d+" to "+names[w] for d,w in sorted(adj[v].items())) for v in range(len(adj)))
    v=start; trace=[]
    for _ in range(2*opt+2):
        prompt=("Navigate to "+names[goal]+". The map is:\n"+chart+"\nYou are in "+names[v]+". Exits: "+", ".join(sorted(adj[v]))+". Return one direction only.")
        response=answer(model,prompt,limit=6)
        m=re.match(r"^[\s*`]*(?:go\s+)?(north|east|south|west)\b",response,re.I)
        move=m.group(1).lower() if m else None
        w=adj[v].get(move,v);trace.append({"at":v,"raw":response,"action":move,"valid":move in adj[v],"to":w});v=w
        if v==goal:break
    return {"won":v==goal,"steps":len(trace),"excessIfWon":len(trace)-opt if v==goal else None,"trace":trace}
def main():
    model=load_model(NAME,REV);out=[]
    for i,s in enumerate(ROUTE_SEEDS):
        adj,start,goal,opt,order=layout(s);runs={}
        for arm,names in ([("familiar",A),("invented",B)] if i%2==0 else [("invented",B),("familiar",A)]):
            runs[arm]=play(model,adj,start,goal,opt,order,names)
        out.append({"seed":s,"adj":adj,"start":start,"goal":goal,"optimal":opt,"labelsPermutation":order,**runs})
    totals={k:sum(r[k]["won"] for r in out) for k in ["familiar","invented"]}
    totals["both"]=sum(r["familiar"]["won"] and r["invented"]["won"] for r in out)
    print(json.dumps({"model":NAME,"revision":REV,"roomNames":{"familiar":A,"invented":B},"totals":totals,"pairs":out},indent=2))
if __name__=="__main__":main()
