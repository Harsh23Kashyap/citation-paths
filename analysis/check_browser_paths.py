"""Check the actual browser path helper against independent path enumeration."""
from pathlib import Path
from itertools import permutations
import subprocess,json
p=Path(__file__).resolve().parents[1]
script="""const fs=require('fs'),vm=require('vm');const code=fs.readFileSync('website/app.js','utf8');const helper=code.slice(code.indexOf('function paths('),code.indexOf('function diagram('));const paths=vm.runInNewContext(helper+';paths',{letters:['A','B','C'],pairs:[[0,1],[0,2],[1,0],[1,2],[2,0],[2,1]]});const rows=JSON.parse(fs.readFileSync('results/study.json')).rows;process.stdout.write(JSON.stringify(rows.map(r=>({id:r.id,views:[r.anchors,...[0,1,2].map(u=>r.anchors&~(1<<u))].map(a=>paths(r.edges,a))}))));"""
actual=json.loads(subprocess.check_output(['node','-e',script],cwd=p,text=True));rows=json.loads((p/'results/study.json').read_text())['rows'];n=0
for r,got in zip(rows,actual):
 assert got['id']==r['id'];edges=[(u,v) for u in range(3) for v in range(3) if u!=v];links={edge for k,edge in enumerate(edges) if r['edges']>>k&1}
 for a,view in zip([r['anchors']]+[r['anchors']&~(1<<u) for u in range(3)],got['views']):
  for u in range(3):
   candidates=[list(path) for length in range(1,4) for path in permutations(range(3),length) if path[0]==u and a>>path[-1]&1 and all(edge in links for edge in zip(path,path[1:]))]
   expected=min(candidates,key=lambda route:(len(route),route)) if candidates else None
   assert view[u]==expected,(r['id'],a,u,view[u],expected);n+=1
out={'actual_frontend_helper_checked':True,'graph_view_node_states':n,'independent_reference':'All vertex-simple paths sorted by length and lexicographic node order','frontend_sha256':__import__('hashlib').sha256((p/'website/app.js').read_bytes()).hexdigest()}
(p/'analysis/browser-path-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
