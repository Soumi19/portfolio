"""Check the generated site, including relative URLs and in-page navigation."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
import json, sys
base=Path(__file__).resolve().parents[1]
if '--in-place' not in sys.argv:base=base/'dist'
refs=[]
pages={}
class Document(HTMLParser):
    def __init__(self,path):
        super().__init__()
        self.path=path
        self.ids=set()
        self.h1=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, (self.path,a['id'])
            self.ids.add(a['id'])
        if tag=='h1':self.h1+=1
        if tag=='img':assert 'alt' in a
        if 'data-file' in a:assert (base/a['data-file']).is_file()
        for attr in ('href','src'):
            if attr in a:refs.append((self.path,a[attr]))
for path in base.rglob('index.html'):
    if path.relative_to(base).parts[0] in ('.git','dist','scripts'):continue
    parser=Document(path)
    parser.feed(path.read_text(encoding='utf-8'))
    if path.parent.name!='technical-writing':assert parser.h1==1,(path,parser.h1)
    pages[path]=parser.ids
for path,target in refs:
    url=urlsplit(target)
    if url.scheme:
        assert url.scheme in ('tel','mailto','https'),(path,target)
        continue
    dest=(path.parent/unquote(url.path)).resolve()
    if dest.is_dir():dest/='index.html'
    assert dest.is_relative_to(base) and dest.is_file(),(path,target)
    if url.fragment:assert url.fragment in pages[dest],(path,target)
for name in ('sitemap.xml','image-sitemap.xml'):ET.parse(base/name)
feed=json.loads((base/'feed.json').read_text())['items']
assert len({a['url'] for a in feed})==len(feed)
assert (base/'CNAME').read_text().strip()=='soumiganguly.com'
assert len(list((base/'sample-assets').glob('*.pdf')))>=23
print(f'PASS: {len(pages)} HTML routes, {len(refs)} links and resources, 2 sitemaps and article feed')
