"""Refresh attributable publications and public GitHub repositories independently."""
import os, sys, re, json, datetime, html, time
from urllib.request import Request,urlopen
from urllib.parse import urlsplit, urlunsplit, urljoin, parse_qsl, urlencode
from email.utils import parsedate_to_datetime
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

DATA=Path(__file__).resolve().parents[1]/'data'
USER='Soumi19'
HT='https://www.hindustantimes.com/feeds/rss/ht-insight/rssfeed.xml'
MEDIUM='https://medium.com/feed/@soumiganguly2021'
MUCK='https://muckrack.com/soumi-ganguly-1/articles'
ZNET='https://znetwork.org/author/soumi-ganguly/'
def safe_url(url):
    try:
        x=urlsplit(url)
        return x.scheme=='https' and x.hostname and '.' in x.hostname and not x.username and not x.password and not re.search(r'[\s\\\x00-\x1f]',url)
    except ValueError:return False
def clean(url):
    if not url or not safe_url(url):return ''
    x=urlsplit(url)
    args=[(k,v) for k,v in parse_qsl(x.query) if k not in ('source','ref','fbclid','amp') and not k.startswith('utm_')]
    return urlunsplit(('https',x.netloc.lower(),x.path.replace('.amp.html','.html'),urlencode(args),''))
def key(row):
    url=clean(row.get('url',''))
    mid=re.search(r'[-/]([a-f0-9]{12})/?$',urlsplit(url).path)
    return ('medium:'+mid[1]) if mid and (row.get('source')=='Medium' or 'medium.com/' in url or row.get('readerId')) else url.rstrip('/')
def merge_articles(*lists):
    merged={}
    for rows in lists:
        for row in rows:
            if not row.get('title') or not clean(row.get('url')):continue
            r=dict(row,url=clean(row['url']),source=row.get('source') or row.get('publisher') or urlsplit(row['url']).hostname)
            k=key(r)
            if k not in merged:merged[k]=r
            else:
                for field,v in r.items():
                    if v and not merged[k].get(field):merged[k][field]=v
    return sorted(merged.values(),key=lambda r:r.get('date') or '',reverse=True)
def fetch(url):
    head={'User-Agent':'SoumiGangulyPortfolio/2.0 (+https://soumiganguly.com)'}
    if url.startswith('https://api.github.com/'):
        head['Accept']='application/vnd.github+json'
        if os.environ.get('GH_TOKEN'):head['Authorization']='Bearer '+os.environ['GH_TOKEN']
    for retry in range(2):
        try:
            with urlopen(Request(url,headers=head),timeout=18) as r:
                if urlsplit(r.url).hostname!=urlsplit(url).hostname:raise ValueError('Unexpected redirect')
                return r.read(8*1024*1024).decode('utf-8','replace')
        except Exception:
            if retry:raise
            time.sleep(2)
def repositories():
    result={}
    for page in range(1,101):
        rows=json.loads(fetch(f'https://api.github.com/users/{USER}/repos?type=owner&sort=created&direction=desc&per_page=100&page={page}'))
        if not isinstance(rows,list):raise ValueError('Invalid repository list')
        for r in rows:
            name=r.get('name','')
            if r.get('private') is not False or r.get('owner',{}).get('login','').lower()!=USER.lower():continue
            if not re.fullmatch(r'[a-zA-Z0-9_.-]+',name) or name in ('.','..'):continue
            if r.get('html_url','').lower()!=f'https://github.com/{USER}/{name}'.lower():continue
            result[r['id']]={k:r.get(k) for k in ('id','name','html_url','created_at','pushed_at','description','language','topics','stargazers_count','homepage','fork','archived')}
        if len(rows)<100:break
    else:raise ValueError('Incomplete pagination')
    if not result:raise ValueError('Empty GitHub response')
    return sorted(result.values(),key=lambda r:r['created_at'],reverse=True)
def normal_date(value):
    if not value:return ''
    try:return parsedate_to_datetime(value).astimezone(ZoneInfo('Asia/Kolkata')).date().isoformat()
    except (ValueError,TypeError,OverflowError):pass
    try:return datetime.date.fromisoformat(value[:10]).isoformat()
    except ValueError:pass
    for fmt in ('%B %d, %Y','%b %d, %Y','%d %B %Y','%d %b %Y'):
        try:return datetime.datetime.strptime(value.strip(),fmt).date().isoformat()
        except ValueError:pass
    return ''
def medium():
    body=fetch(MEDIUM)
    if '<!DOCTYPE' in body.upper():raise ValueError('Unexpected XML declaration')
    channel=ET.fromstring(body).find('channel')
    if channel is None:raise ValueError('Invalid Medium feed')
    for item in channel.findall('item'):
        title=html.unescape(item.findtext('title','')).strip()
        link=clean(item.findtext('link','').strip())
        date=normal_date(item.findtext('pubDate'))
        if link and title and date and re.search(r'[a-f0-9]{12}/?$',urlsplit(link).path):
            yield dict(title=title,url=link,date=date,source='Medium')
class AuthorHeadings(HTMLParser):
    """Retain headline links together with the byline and date preceding the next heading."""
    def __init__(self,base):
        super().__init__()
        self.base=base
        self.rows=[]
        self.heading=False
        self.row=None
        self.anchor=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ('h1','h2','h3','h4','h5','h6'):
            self.heading=True
            self.row={'title':'','url':'','byline':'','date':'','links':[]}
            self.rows.append(self.row)
        if self.row is None:return
        if tag=='a':
            self.anchor=True
            href=urljoin(self.base,a.get('href') or '')
            if self.heading:self.row['url']=clean(href)
            else:self.row['links'].append(href)
        if tag=='time':self.row['date']=normal_date(a.get('datetime',''))
    def handle_data(self,t):
        if self.row is None:return
        if self.heading and self.anchor:self.row['title']+=t
        elif not self.heading and len(self.row['byline'])<850:self.row['byline']+=' '+t
    def handle_endtag(self,tag):
        if tag=='a':self.anchor=False
        if tag in ('h1','h2','h3','h4','h5','h6'):self.heading=False
def profile(base):
    parser=AuthorHeadings(base)
    parser.feed(fetch(base))
    for r in parser.rows:
        title=' '.join(r['title'].split())
        by=' '.join(r['byline'].split())[:340]
        u=r['url']
        if not u or len(title)<7:continue
        h=urlsplit(u).hostname.removeprefix('www.')
        if base==MUCK:
            if h.endswith('muckrack.com') or not any(urlsplit(x).hostname in ('muckrack.com','www.muckrack.com') and urlsplit(x).path.rstrip('/')=='/soumi-ganguly-1' for x in r['links']):continue
        if base==ZNET and (h!='znetwork.org' or not urlsplit(u).path.startswith('/znetarticle/')):continue
        if not re.search(r'\bSoumi\s+Ganguly\b',by,re.I):continue
        match=re.search(r'\b[A-Za-z]{3,9} \d{1,2}, 20\d\d\b|\b\d{1,2} [A-Za-z]{3,9} 20\d\d\b',by)
        dt=r['date'] or (normal_date(match[0]) if match else '')
        if not dt:continue
        source={'znetwork.org':'ZNetwork','theweek.in':'The Week','hindustantimes.com':'Hindustan Times','medium.com':'Medium'}.get(h,h)
        item=dict(title=title,url=u,date=dt,source=source)
        if 'Mahesh Ganguly' in by:item['coauthor']='Mahesh Ganguly'
        yield item
def save(name,items):
    dest=DATA/(name+'.json')
    tmp=dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(items,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    tmp.replace(dest)
def znetwork():
    # A contributor feed can list the first co-author as its sole dc:creator.
    # Accept only the exact author feed and canonical ZNetwork article paths.
    try:
        endpoint=ZNET+'feed/'
        raw=fetch(endpoint)
        if '<!DOCTYPE' in raw.upper():raise ValueError('Unexpected XML declaration')
        # A host analytics snippet sometimes follows the closing RSS tag.
        content,end,_=raw.partition('</rss>')
        channel=ET.fromstring(content+end).find('channel')
        self_link=next((x.get('href') for x in channel if x.get('rel')=='self'),None)
        if self_link and self_link.rstrip('/')!=endpoint.rstrip('/'):raise ValueError('Different author feed')
        posts=[]
        for item in channel.findall('item'):
            title=html.unescape(item.findtext('title','')).strip()
            url=clean(item.findtext('link','').strip())
            date=normal_date(item.findtext('pubDate'))
            if not title or not date or not url.startswith('https://znetwork.org/znetarticle/'):continue
            article=dict(title=title,url=url,source='ZNetwork',date=date)
            if any((x.text or '').strip()=='Mahesh Ganguly' for x in item if x.tag.endswith('creator')):
                article['coauthor']='Mahesh Ganguly'
            posts.append(article)
        if posts:return posts
    except (ValueError,ET.ParseError,TypeError,AttributeError,OSError):
        pass
    return list(profile(ZNET))

def ht_insight():
    """Match an established pair of co-authors, never an isolated name in body copy."""
    raw=fetch(HT)
    if '<!DOCTYPE' in raw.upper():raise ValueError('Unexpected XML declaration')
    for item in ET.fromstring(raw).findall('.//item'):
        title=html.unescape(item.findtext('title','')).strip()
        link=clean(item.findtext('link','').strip())
        dt=normal_date(item.findtext('pubDate'))
        by=', '.join(str(x.text or '') for x in item if x.tag.split('}')[-1] in ('author','creator'))
        if not by.strip():
            intro=html.unescape(re.sub('<[^>]*>', ' ',item.findtext('description','')))
            if re.match(r'(?i)^\s*(?:by |authors? |this article is authored by)',intro):by=intro[:240]
        if not title or not dt or not link or urlsplit(link).hostname not in ('www.hindustantimes.com','hindustantimes.com'):continue
        if all(re.search(r'\b'+name+r'\s+Ganguly\b',by,re.I) for name in ['Soumi','Mahesh']):
            yield dict(title=title,url=link,date=dt,source='Hindustan Times',coauthor='Mahesh Ganguly')
def refresh():
    def read(name):return json.loads((DATA/(name+'.json')).read_text())
    found=[]
    jobs={'GitHub':repositories,'Medium':medium,'HT Insight':ht_insight,'ZNetwork':znetwork,'Muck Rack':lambda:profile(MUCK)}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures={k:pool.submit(lambda fn:list(fn()),fn) for k,fn in jobs.items()}
        for k,v in futures.items():
            try:
                rows=v.result()
                if not rows and k!='HT Insight':raise ValueError('No valid entries')
                if k=='GitHub':
                    # A sync commit would otherwise keep changing its own last-push date.
                    for row in rows:
                        if row['name'].lower()=='portfolio':row['pushed_at']=None
                    save('repositories',rows)
                else:found.extend(rows)
                print(k,len(rows),'valid items')
            except Exception as err:print(f'::warning::{k} retained the previous snapshot ({type(err).__name__})')
    if found:
        known=read('articles')+json.loads((DATA.parent/'publications-approved.json').read_text())
        ids={key(r) for r in known}
        save('discovered',[r for r in merge_articles(found,read('discovered')) if key(r) not in ids])
if __name__=='__main__':refresh()
