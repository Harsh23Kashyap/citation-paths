"""Independent simple-path enumeration and Boolean closure verifier."""
from pathlib import Path
from itertools import permutations
import json,hashlib,copy
P=Path(__file__).resolve().parent

def verify(data):
    inputs=json.loads((P/'inputs.json').read_text());rows=data['rows'];assert len(rows)==len(inputs)==512
    trials=0;path_checks=0
    edge_pairs=[(a,b) for a in range(3) for b in range(3) if a!=b]
    for c,r in zip(inputs,rows):
        assert all(r[k]==v for k,v in c.items());e,a=c['edges'],c['anchors'];links={pair for i,pair in enumerate(edge_pairs) if e&(2**i)}
        def routes(node,anchors):
            candidates=[]
            for length in range(1,4):
                for route in permutations(range(3),length):
                    if route[0]!=node or not anchors&(2**route[-1]):continue
                    if all((x,y) in links for x,y in zip(route,route[1:])):candidates.append(list(route))
            return sorted(candidates,key=lambda x:(len(x),x))
        allroutes=[routes(u,a) for u in range(3)];g=sum(2**u for u,v in enumerate(allroutes) if v)
        assert r['traceable']==g;assert r['paths']==[v[0] if v else None for v in allroutes];path_checks+=3
        cited=sum(2**u for u in range(3) if a&(2**u) or any(x==u for x,y in links));assert r['citation_present']==cited and r['direct_only']==a
        assert r['untraceable_cited']==cited-g # Reachable always has a citation or own anchor.
        assert r['indirect_only']==g-a
        reach=[[int((u,v) in links) for v in range(3)] for u in range(3)]
        for k in range(3):
            for u in range(3):
                for v in range(3):reach[u][v]=reach[u][v] or (reach[u][k] and reach[k][v])
        cyc=sum(2**u for u in range(3) if reach[u][u]);assert r['cycles']==cyc and r['untraceable_cycles']==(cyc&~g)
        for source in range(3):
            remaining=a-(2**source) if a&(2**source) else a
            removed=sum(2**u for u in range(3) if routes(u,remaining));assert r['withdrawn'][source]==removed;assert removed&~g==0;path_checks+=3
            trials+=bool(a&(2**source))
    return dict(graphs=len(rows),node_path_checks=path_checks,present_anchor_trials=trials)
if __name__=='__main__':
    raw=(P/'results/study.json').read_bytes();d=json.loads(raw);out=verify(d);mutants=[]
    for kind in ['traceable_mask','witness_path','anchor_input','missing_row']:
        m=copy.deepcopy(d)
        if kind=='traceable_mask':m['rows'][0]['traceable']=7
        elif kind=='witness_path':m['rows'][0]['paths'][0]=[0]
        elif kind=='anchor_input':m['rows'][0]['anchors']=1
        else:m['rows'].pop()
        try:verify(m)
        except (AssertionError,KeyError):mutants.append(kind)
        else:raise AssertionError('Corruption accepted '+kind)
    out.update(mutants_rejected=mutants,raw_sha256=hashlib.sha256(raw).hexdigest(),independent=True);(P/'results/independent-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
