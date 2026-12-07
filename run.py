"""Exact authored citation-graph census; structural reachability, not truth."""
from pathlib import Path
from collections import deque
import hashlib,json,time,platform
P=Path(__file__).resolve().parent
EDGES=[(0,1),(0,2),(1,0),(1,2),(2,0),(2,1)]
def adjacency(e):return [[v for k,(u,v) in enumerate(EDGES) if e>>k&1 and u==i] for i in range(3)]
def grounded(adj,a):
    state=a
    while True:
        after=state
        for u in range(3):
            if any(state>>v&1 for v in adj[u]):after|=1<<u
        if after==state:return state
        state=after

def path(adj,a,start):
    queue=deque([[start]])
    while queue:
        route=queue.popleft()
        if a>>route[-1]&1:return route
        for nxt in adj[route[-1]]:
            if nxt not in route:queue.append(route+[nxt])
    return None

def cyclic(adj,start):
    queue=list(adj[start]);seen=set()
    while queue:
        node=queue.pop()
        if node==start:return True
        if node not in seen:seen.add(node);queue.extend(adj[node])
    return False

def evaluate(c):
    adj=adjacency(c['edges']);a=c['anchors'];g=grounded(adj,a)
    cited=a|sum(1<<u for u in range(3) if adj[u]);cycles=sum(1<<u for u in range(3) if cyclic(adj,u))
    return dict(**c,citation_present=cited,direct_only=a,traceable=g,untraceable_cited=cited&~g,indirect_only=g&~a,cycles=cycles,untraceable_cycles=cycles&~g,paths=[path(adj,a,u) for u in range(3)],withdrawn=[grounded(adj,a&~(1<<u)) for u in range(3)])
def run():return {'schema':1,'title':'Citation Paths','edge_order':EDGES,'rows':[evaluate(c) for c in json.loads((P/'inputs.json').read_text())],'scope':'512 authored three-assertion citation graphs; structural paths, no legal judgments'}
if __name__=='__main__':
 t=time.perf_counter();data=run();raw=(json.dumps(data,separators=(',',':'))+'\n').encode();(P/'results/study.json').write_bytes(raw);rows=data['rows']
 summary=dict(graphs=len(rows),graph_node_pairs=len(rows)*3,citation_present_without_source_pairs=sum(r['untraceable_cited'].bit_count() for r in rows),graphs_with_cited_without_source=sum(bool(r['untraceable_cited']) for r in rows),traceable_pairs=sum(r['traceable'].bit_count() for r in rows),direct_only_missed_pairs=sum(r['indirect_only'].bit_count() for r in rows),graphs_with_untraceable_cycle=sum(bool(r['untraceable_cycles']) for r in rows),present_anchor_trials=sum(r['anchors'].bit_count() for r in rows),lost_node_paths=sum((r['traceable']&~r['withdrawn'][u]).bit_count() for r in rows for u in range(3) if r['anchors']>>u&1),sha256=hashlib.sha256(raw).hexdigest())
 (P/'results/summary.json').write_text(json.dumps(summary,indent=2)+'\n');(P/'analysis/run.json').write_text(json.dumps(dict(command='python3 run.py',seconds=time.perf_counter()-t,python=platform.python_version(),platform=platform.platform()),indent=2)+'\n');print(json.dumps(summary,indent=2))
