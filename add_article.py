#!/usr/bin/env python3
"""Manage the static article catalogue. Requires beautifulsoup4."""
import argparse, json, math, re, shutil, tempfile
from pathlib import Path
from datetime import datetime
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent
DIR=ROOT/'articles'; CATALOG=ROOT/'assets/articles.json'
CATEGORIES=['Post-Quantum Cryptography','Homomorphic Encryption','Integrity & Verifiable Computation','Privacy-Preserving Technologies','AI & Cryptography','Other']
# Reading order, difficulty and fallback tags for existing articles.
KNOWN={
'lattice-cryptography-dependency':(0,1,'Intermediate','PQC,Lattices'),
'understanding-lwe-ring-lwe-module-lwe':(0,2,'Advanced','LWE,Ring-LWE,Module-LWE'),
'hybrid-cryptography':(0,3,'Intermediate','PQC,Hybrid Cryptography'),
'128-bit-post-quantum-security':(0,4,'Advanced','PQC,Security Estimation'),
'rise-and-fall-of-sike':(0,5,'Advanced','SIKE,Isogenies'),
'beyond-lattices':(0,6,'Intermediate','PQC,Code-Based Cryptography,Hash-Based Signatures'),
'pqc-migration':(0,7,'Introductory','PQC,Migration'),
'homomorphic-encryption-introduction':(1,1,'Introductory','FHE,LWE'),
'choosing-homomorphic-encryption-scheme':(1,2,'Advanced','BFV,BGV,CKKS,TFHE'),
'bootstrapping':(1,3,'Advanced','FHE,Bootstrapping'),
'fhe-practicality':(1,5,'Intermediate','FHE,Performance,Benchmarking'),
'anthropic-cryptanalysis':(4,1,'Intermediate','AI,Cryptanalysis')}
FIELDS=['category','type','difficulty','order','date','tags','author']
def atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
        f.write(data); tmp=Path(f.name)
    tmp.replace(path)
def parse(path, legacy=None, overrides=None):
    s=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
    def meta(n):
        x=s.find('meta',attrs={'name':n}); return x.get('content','').strip() if x else ''
    def txt(sel):
        x=s.select_one(sel); return x.get_text(' ',strip=True) if x else ''
    if not s.head or not s.select_one('h1') or not s.select_one('article'): raise ValueError(f'{path.name}: missing head, h1 or article')
    label=txt('header .page-label').split('·',1); byline=txt('header .article-meta').split('·',1)
    k=KNOWN.get(path.stem); old=legacy or {}; category=label[0].strip()
    if category=='AI & Cryptanalysis': category=CATEGORIES[4]
    defaults=dict(category=CATEGORIES[k[0]] if k else category if category in CATEGORIES else 'Other',type=label[1].strip() if len(label)>1 else 'Research Perspective',difficulty=k[2] if k else 'Unspecified',order=str(k[1] if k else 999),date=byline[-1].strip() if len(byline)>1 else '',tags=','.join(old.get('tags',[])) or (k[3] if k else ''),author=byline[0].strip() if len(byline)>1 else 'Olive Chakraborty')
    d={f:meta('article-'+f) or defaults[f] for f in FIELDS}; d.update({k:v for k,v in (overrides or {}).items() if v is not None})
    if d['category'] not in CATEGORIES: raise ValueError(f'{path.name}: invalid category {d["category"]}')
    if d['difficulty'] not in ['Introductory','Intermediate','Advanced','Unspecified']: raise ValueError(f'{path.name}: invalid difficulty')
    d['order']=int(d['order']); assert d['order']>0, 'order must be positive'
    date=d['date']; normalized=''
    for fmt in ('%Y-%m-%d','%d %B %Y','%B %Y','%Y-%m'):
        try:
            dt=datetime.strptime(date,fmt); normalized=dt.strftime('%Y-%m' if fmt in ('%B %Y','%Y-%m') else '%Y-%m-%d'); break
        except ValueError: pass
    if date and not normalized: raise ValueError(f'{path.name}: unrecognized date {date}')
    d['date']=normalized; d['tags']=[x.strip() for x in d['tags'].split(',') if x.strip()] if isinstance(d['tags'],str) else d['tags']
    body=txt('article'); desc=meta('description') or old.get('description') or (body[:200].rsplit(' ',1)[0]+'…')
    return dict(d,title=txt('h1'),description=desc,url='articles/'+path.name,readingTime=max(1,math.ceil(len(body.split())/220))),s
def embed(s,d):
    for f in FIELDS:
        name='article-'+f; x=s.find('meta',attrs={'name':name})
        if not x: x=s.new_tag('meta',attrs={'name':name}); s.head.append(x)
        x['content']=','.join(d[f]) if f=='tags' else str(d[f])
    if not s.find('meta',attrs={'name':'description'}): s.head.append(s.new_tag('meta',attrs={'name':'description','content':d['description']}))
    if not s.find('script',src='../assets/articles.js'): s.body.append(s.new_tag('script',src='../assets/articles.js',defer=True))
    if not s.find('link',href='../assets/articles-catalogue.css'): s.head.append(s.new_tag('link',rel='stylesheet',href='../assets/articles-catalogue.css'))
    return str(s)
def collect():
    return [parse(p)[0] for p in sorted(DIR.glob('*.html'))]
def rebuild():
    entries=collect(); atomic(CATALOG,json.dumps(entries,ensure_ascii=False,indent=2)+'\n'); print(f'Catalogue: {len(entries)} articles')
def backup():
    dest=ROOT/'.article-backups'/datetime.now().strftime('%Y%m%d-%H%M%S-%f'); dest.mkdir(parents=True)
    if DIR.exists(): shutil.copytree(DIR,dest/'articles')
    if CATALOG.exists(): shutil.copy2(CATALOG,dest/'articles.json')
    print('Backup:',dest)
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('file',nargs='?',type=Path)
    g=p.add_mutually_exclusive_group(); g.add_argument('--rebuild',action='store_true'); g.add_argument('--list',action='store_true'); g.add_argument('--validate',action='store_true'); g.add_argument('--remove'); g.add_argument('--update',action='store_true')
    for f in ['category','difficulty','date','type']: p.add_argument('--'+f)
    p.add_argument('--order',type=int); p.add_argument('--tags',nargs='+'); a=p.parse_args()
    if a.list:
        for d in sorted(collect(),key=lambda x:(CATEGORIES.index(x['category']),x['order'])): print(d['category'],d['order'],d['title'],sep=' | ')
    elif a.validate:
        entries=collect(); saved=json.loads(CATALOG.read_text()) if CATALOG.exists() else None
        if saved!=entries: p.error('Catalogue missing or stale; run --rebuild')
        if len({d['title'] for d in entries})!=len(entries): p.error('Duplicate titles')
        for d in entries:
            if d['category']=='Other' or d['difficulty']=='Unspecified' or not d['date'] or d['order']==999: print('Review metadata:',d['url'])
        print(f'Validated {len(entries)} articles')
    elif a.rebuild: rebuild()
    elif a.remove:
        if not re.fullmatch(r'[A-Za-z0-9_-]+',a.remove): p.error('Use a filename stem without .html')
        target=DIR/(a.remove+'.html');
        if not target.is_file(): p.error('Article not found')
        backup(); target.unlink(); rebuild()
    elif a.file:
        if not re.fullmatch(r'[A-Za-z0-9_-]+\.html',a.file.name): p.error('Use a URL-safe .html filename')
        target=DIR/a.file.name
        if target.exists()!=a.update: p.error('Use --update for existing articles; omit it for new ones')
        overrides={f:getattr(a,f,None) for f in FIELDS}; d,s=parse(a.file,overrides=overrides)
        collect(); backup(); atomic(target,embed(s,d)); rebuild()
    else: p.error('Specify a file or management command')
if __name__=='__main__': main()
