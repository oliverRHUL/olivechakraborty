from pathlib import Path
import re
for p in Path('.').glob('*.html'):
    s=p.read_text(encoding='utf-8')
    if 'href="articles.html"' in s: continue
    pattern=r'(<li>\s*<a\b[^>]*href=["\']supervision\.html["\'][^>]*>.*?</a>\s*</li>)'
    new,n=re.subn(pattern,r'\1\n            <li><a href="articles.html">Articles</a></li>',s,count=1,flags=re.S)
    if n: p.write_text(new,encoding='utf-8'); print('Updated',p)
    else: print('Check manually:',p)
