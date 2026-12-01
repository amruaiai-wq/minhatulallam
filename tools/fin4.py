import json,glob,sys
V=sys.argv[1]; START=int(sys.argv[2])
raw=open(f'vol{V}/toc.json','rb').read(); toc=json.loads(raw)
dump=lambda t: json.dumps(t,ensure_ascii=False,indent=1).replace('\n','\r\n').encode()+b'\r\n'
assert dump(toc)==raw
ents={}; byba={}
for f in sorted(glob.glob(f'vol{V}/entries/*.json')):
  e=json.load(open(f)); ents[f]=e; byba.setdefault((e['bab'],e['topic_ar']),[]).append(e)
  assert e['id']==f'v{V}-'+f.split('/')[-1][:-5],f
  assert [s['wajh'] for s in e['sections']]==list(range(1,len(e['sections'])+1)),f
  if not 3<=len(e['key_rulings_th'])<=5: print('kr',f,len(e['key_rulings_th']))
nos=sorted(h['no'] for e in ents.values() for h in e['hadith'])
DUP={'10':[1573]}.get(V,[])  # the book prints 1573 twice (27/1573, 28/1573)
for d in DUP: nos.remove(d)
assert not nos or nos==list(range(START,nos[-1]+1)),nos
n=0; used=set()
for b in toc['babs']:
  for t in b['topics']:
    c=byba.get((b['id'],t['ar']),[])
    if len(c)>1: c=[e for e in c if e['pages'][0]==t['page']]  # duplicate headings: match by start page
    if c: t['hadith_nos']=[h['no'] for h in c[0]['hadith']]; n+=1; used.add(c[0]['id'])
print(n,len(ents),nos[-1] if nos else None)
missing=[(e['bab'],e['topic_ar']) for e in ents.values() if e['id'] not in used]
assert not missing, missing
open(f'vol{V}/toc.json','wb').write(dump(toc))
