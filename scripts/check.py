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

# Inspect the generated sitemap, not legacy files retained for old inbound links.
import re
origin='https://soumiganguly.com/'
locations=[n.text for n in ET.parse(base/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(set(locations))==len(locations)
assert all(u in locations for u in (origin,origin+'writing/',origin+'articles/',origin+'projects/'))
for url in locations:
    assert url.startswith(origin) and url.endswith('/'),url
    file=base/unquote(url[len(origin):])/'index.html'
    page=file.read_text(encoding='utf-8')
    assert page.count('<link rel="canonical"')==1 and f'<link rel="canonical" href="{url}">' in page,url
    assert len(re.findall(r'<title>[^<]+</title>',page))==1,url
    assert len(re.findall(r'<meta name="description" content="[^"]+">',page))==1,url
    nodes=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',page,re.S)[1])['@graph']
    record=next(node for node in nodes if node.get('@id')==url+'#page')
    assert record['url']==url and record['description'],url
    if url!=origin:
        crumb=next(node for node in nodes if node['@type']=='BreadcrumbList')
        assert crumb['itemListElement'][-1]['item']==url,url
    if record.get('mainEntity'):
        assert record['mainEntity']['@id'] in {n.get('@id') for n in nodes},url
    if url.startswith(origin+'samples/'):
        assert 'sample-notes' in page,url
    if url.startswith(origin+'projects/work-') and 'GitHub project' not in page:
        assert 'case-note' in page,url
    for node in nodes:
        if node['@type']=='ItemList':
            assert all(x['url'] in locations for x in node['itemListElement'] if x['url'].startswith(origin)),url
print(f'PASS: canonical links, metadata and structured data on {len(locations)} sitemap pages')
