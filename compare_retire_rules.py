import os; os.makedirs("src", exist_ok=True); os.makedirs("zips", exist_ok=True)
import json,re,zipfile,os,urllib.request,collections,time,subprocess
d=json.load(open('src/scan.json'));V=d['V'];J=json.load(open('src/jsrepo.json'))
J=J.get('advisories',J) if 'jquery' not in J else J
vr=r'[0-9][0-9.a-z_\-]+'
bad=0
def C(xs):
  global bad
  o=[]
  for x in xs:
    try:o.append(re.compile(x.replace('§§version§§',vr)))
    except re.error: bad+=1
  return o
ext=[(n,e['vulnerabilities'],C(e.get('extractors',{}).get('filecontent',[])),C(e.get('extractors',{}).get('filename',[]))) for n,e in J.items() if 'vulnerabilities' in e]
print('uncompilable patterns',bad)
def ver(v): return [int(x) if x.isdigit() else -1 for x in re.split(r'[.\-]',v)]
def lt(a,b):
  a,b=ver(a),ver(b);n=max(len(a),len(b));return a+[0]*(n-len(a))<b+[0]*(n-len(b))
res={};T=0
for s in d['R']:
  p=f'zips/{s}.zip'
  if not os.path.exists(p):
    open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://downloads.wordpress.org/plugin/{s}.zip',headers={'User-Agent':'haibike-nova/1.0'}),timeout=120).read());time.sleep(.3)
  F=set()
  with zipfile.ZipFile(p) as z:
    for i in z.infolist():
      if not i.filename.endswith('.js') or i.file_size>4e6: continue
      t=z.read(i).decode('utf8','ignore');b=i.filename.split('/')[-1]
      for n,vs,fc,fn in ext:
        for rx,tx in [(r,t) for r in fc]+[(r,b) for r in fn]:
          m=rx.search(tx)
          if m:
            v=m.group(1) if m.groups() else None
            if v:
              hit=any(('below' not in q or lt(v,q['below'])) and ('atOrAbove' not in q or not lt(v,q['atOrAbove'])) and v not in q.get('excludes',[]) for q in vs)
              F.add((n,v,hit))
            break
  res[s]=sorted(F)
mine={s for s,r in d['R'].items() if any(V['|'.join(l)] for l in r['libs'])}
ret={s for s,f in res.items() if any(x[2] for x in f)}
print('entries',len(ext),'mine',len(mine),'retire rules',len(ret),'both',len(mine&ret),'either',len(mine|ret))
print('only mine',collections.Counter('%s@%s'%(l[1],l[2]) for s in mine-ret for l in d['R'][s]['libs'] if V['|'.join(l)]))
print('only retire',collections.Counter(f'{n}@{v}' for s in ret-mine for n,v,h in res[s] if h))
print('any version read by retire rules',sum(bool(f) for f in res.values()),'by either',sum(bool(res[s]) or bool(d['R'][s]['libs']) for s in res))
json.dump(res,open('src/retire.json','w'))
