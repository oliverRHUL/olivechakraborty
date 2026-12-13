#!/usr/bin/env python3
from add_article import *
from urllib.parse import urlsplit

def main():
    p=argparse.ArgumentParser(); p.add_argument('--legacy',type=Path,help='Old articles.html, for preserving card tags and descriptions'); p.add_argument('--dry-run',action='store_true'); a=p.parse_args()
    old={}; source=a.legacy or ROOT/'articles.html'
    if source.exists():
        s=BeautifulSoup(source.read_text(encoding='utf-8'),'html.parser')
        for card in s.select('.article-card'):
            link=card.select_one('a[href*="articles/"]');
            if not link: continue
            tags=[x.get_text(' ',strip=True) for x in card.select('.tag, .article-tag, .tags span, .article-tags span')]
            desc=next((x.get_text(' ',strip=True) for x in card.select('p') if 'article-meta' not in x.get('class',[])), '')
            old[Path(urlsplit(link['href']).path).name]={'tags':tags,'description':desc}
    plans=[(f,*parse(f,old.get(f.name))) for f in sorted(DIR.glob('*.html'))]
    if not plans: p.error('No article HTML files found')
    for f,d,s in plans: print(d['category'],d['order'],f.name,sep=' | ')
    if a.dry_run: return
    backup()
    for f,d,s in plans: atomic(f,embed(s,d))
    rebuild()
if __name__=='__main__': main()
