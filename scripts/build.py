"""Render the GitHub Pages site. Standard library only, Python 3.11+."""
import datetime, json, re, shutil, sys
from pathlib import Path
from html import escape
from urllib.parse import urlsplit, quote
from editorial import META, READING, LEADS, SAMPLES, CASES, REPO_LINKS
from design import icon, portrait
from feeds import merge_articles, safe_url

ROOT=Path(__file__).resolve().parent.parent
IN_PLACE='--in-place' in sys.argv
OUTPUT=ROOT if IN_PLACE else ROOT/'dist'
OUTPUT.mkdir(exist_ok=True)
# The GitHub distribution keeps static input assets at repository root.
if not IN_PLACE and (ROOT/'images').is_dir():
    for item in ('images','vendor','sample-assets','icons','fonts'):
        shutil.copytree(ROOT/item,OUTPUT/item,dirs_exist_ok=True)
    for item in ('site.css','site.js','guide.js','favicon.svg','CNAME','.nojekyll'):
        shutil.copy2(ROOT/item,OUTPUT/item)
def load(n):
    return json.loads((ROOT/n).read_text(encoding='utf-8'))
def data(key):return load('data/'+key+'.json')
d=data('portfolio')
p=data('profile')
pages=p['pages']
services=p['services']
reviews=data('reviews')
repos=sorted(data('repositories'),key=lambda x:x.get('created_at') or '',reverse=True)
articles=merge_articles(load('publications-approved.json'),data('articles'),data('discovered'))
docs={x['id']:x for x in data('article-documents')}
domain='https://soumiganguly.com'
email='contact@soumiganguly.com'
links={'LinkedIn':'https://www.linkedin.com/in/soumi-ganguly-437400216','GitHub':'https://github.com/Soumi19','Medium':'https://medium.com/@soumiganguly2021','Muck Rack':'https://muckrack.com/soumi-ganguly-1','WhatsApp':'https://wa.me/919477304172'}
names={'':'Home','experience':'Experience','education':'Education','about':'About','resume':'Résumé','reviews':'Client reviews','services':'Services','projects':'Projects','articles':'Articles','writing':'Technical writing','data-ai':'Data & AI','web-development':'Web development','crm':'Custom CRM','digital-marketing':'Digital marketing','social-branding':'Social branding','academic-research-support':'Academic research support','dissertation-thesis-support':'Dissertation & thesis support','student-data-analysis':'Research data analysis','international-services':'International services','glossary':'Glossary','contact':'Contact'}
slugs=dict(zip(list(services)[:6],['writing','data-ai','web-development','crm','digital-marketing','social-branding']))
routes={}
def e(s):return escape(str(s or ''),quote=True)
def join(it):return ''.join(it)
def day(s):
    try:return datetime.date.fromisoformat(s[:10]).strftime('%d %b %Y').lstrip('0')
    except (TypeError, ValueError):return ''
def a(url,label,cl='',other=''):
    ext=url.startswith('https://')
    if ext and not safe_url(url):raise ValueError('Invalid external address')
    if not ext and not url.startswith(('mailto:','tel:','#','@/','?')):
        url='@/'+url+('/' if url and '/' not in url[-1:] and '?' not in url and '#' not in url else '')
    return '<a href="'+e(url)+'"'+(' class="'+cl+'"' if cl else '')+(' target="_blank" rel="noopener noreferrer"' if ext else '')+other+'>'+label+'</a>'
def pic(path,alt='',cl='',lazy=True):
    path=path.lstrip('/')
    if not (OUTPUT/path).is_file():raise FileNotFoundError(path)
    return f'<img src="@/{e(path)}" alt="{e(alt)}" class="{cl}" decoding="async"'+(' loading="lazy"' if lazy else '')+'>'
def taglist(items):
    if not any(items):return ''
    return '<ul class="tags">'+join('<li>'+e(t)+'</li>' for t in items if t)+'</ul>'
def bullets(items):return '<ul class="list">'+join('<li>'+e(t)+'</li>' for t in items if t)+'</ul>'
def navlinks(ls):return join(a(k,e(names[k])) for k in ls)
def wrap(content,cl='block'):return f'<section class="{cl}"><div class="wrap">{content}</div></section>'
def heading(title,label='',link='',linktext=''):
    return '<div class="section-title"><div>'+('<div class="kicker">'+e(label)+'</div>' if label else '')+'<h2>'+title+'</h2></div>'+(a(link,linktext,'line-link') if link else '')+'</div>'
def brand():return a('',pic('favicon.svg',lazy=False)+'<span>Soumi Ganguly</span>','brand')
def socials():
    return '<div class="social">'+join(a(links[n],icon(i),'',f' aria-label="{n}" title="{n}"') for n,i in [('LinkedIn','in'),('GitHub','github'),('Medium','medium')])+'</div>'
def header(route):
    key=route.split('/')[0]
    active='about' if key in ('experience','education','resume') else 'writing' if key=='samples' else 'services' if key in list(slugs.values())[1:]+['academic-research-support','dissertation-thesis-support','student-data-analysis','international-services'] else key
    def item(k):
        return a(k,('Writing' if k=='writing' else names[k]),'nav-item'+(' current' if k==active else ''),' aria-current="page"' if route==k else '')
    return f'''<a class="skip" href="#main">Skip to content</a><header class="top"><div class="wrap nav-wrap">
    {brand()}<nav id="nav" aria-label="Main">{join(item(k) for k in ['','about','services','projects','articles','writing'])}<div class="extras">{navlinks(['experience','education','resume','reviews','contact'])}</div></nav>
    <div class="end"><button class="theme" aria-label="Switch to dark mode">{icon('moon')}{icon('sun')}</button>
    {a('contact',icon('mail')+'Let’s talk','btn small')}
    <button class="toggle" aria-label="Menu" aria-expanded="false" aria-controls="nav">{icon('menu')}{icon('close')}</button></div></div></header>'''
def footer(route):
    cta='' if route=='contact' else wrap(f'''<div><div class="kicker">Work with me</div><h2>Have a project <i>in mind?</i></h2></div><div class="actions">{a('contact',icon('mail')+'Get in touch','btn')}{a(links['WhatsApp'],icon('whatsapp')+'WhatsApp','btn ghost')}</div>''','cta')
    return cta+f'''<footer><div class="wrap"><div class="footgrid">
    <div>{brand()}<p>Howrah, West Bengal, India</p>{a('mailto:'+email,email,'line-link')}{socials()}</div>
    <div><b>Profile</b>{navlinks(['about','experience','education','resume','reviews'])}</div>
    <div><b>Explore</b>{navlinks(['projects','articles','writing','services','glossary'])}</div>
    <div><b>Connect</b>{navlinks(['contact','international-services'])}{a(links['Muck Rack'],'Muck Rack')}{a(links['WhatsApp'],'WhatsApp')}<button class="guide-open">Portfolio assistant</button></div>
    </div><div class="copyright">© {datetime.date.today().year} Soumi Ganguly <a href="#main">Back to top</a></div></div></footer>'''
def breadcrumbs(route, name):
    trail=[('','Home')]
    if route.startswith('articles/'):trail.append(('articles','Articles'))
    elif route.startswith('projects/'):trail.append(('projects','Projects'))
    elif route.startswith('samples/'):trail.append(('writing','Technical writing'))
    elif route in slugs.values():trail.append(('services','Services'))
    trail.append((route,name))
    return {'@type':'BreadcrumbList', '@id':domain+'/'+route+'/#breadcrumbs',
            'itemListElement':[{'@type':'ListItem','position':i,'name':label,'item':domain+'/'+(slug+'/' if slug else '')} for i,(slug,label) in enumerate(trail,1)]}

def itemlist(items):
    return {'@type':'ItemList','itemListElement':[
        {'@type':'ListItem','position':i,'name':label,'url':url if url.startswith('https://') else domain+'/'+url+'/'}
        for i,(url,label) in enumerate(items,1)]}

def graph(route,title,url,desc,image,profile,schema):
    person={'@id':domain+'/#person'}
    site={'@type':'WebSite','@id':domain+'/#website','url':domain+'/','name':'Soumi Ganguly','publisher':person}
    kind={'about':'ProfilePage','projects':'CollectionPage','articles':'CollectionPage','contact':'ContactPage'}.get(route,'WebPage')
    page_info={'@type':kind,'@id':url+'#page','name':title,'url':url,'description':desc,'isPartOf':{'@id':site['@id']},'inLanguage':'en','image':domain+'/'+image.lstrip('/')}
    nodes=[site,profile,page_info]
    if route:
        crumb=breadcrumbs(route,names.get(route,title))
        nodes.append(crumb)
        page_info['breadcrumb']={'@id':crumb['@id']}
    if route in ('','about'):page_info['mainEntity']=person
    if route in slugs.values():
        schema={'@type':'Service','name':names[route],'serviceType':title,'provider':person,'description':desc}
    if schema:
        entity=dict(schema,**{'@id':url+'#work','url':url,'mainEntityOfPage':{'@id':url+'#page'}})
        if entity['@type'] in ('Article','CreativeWork','SoftwareSourceCode'):
            entity.setdefault('author',person)
            entity.update(image=page_info['image'],description=desc)
        nodes.append(entity)
        page_info['mainEntity']={'@id':entity['@id']}
    return {'@context':'https://schema.org','@graph':nodes}

def linkset(items):
    return '<div class="links contextual">'+join(a(url,e(text),'line-link') for url,text in items)+'</div>'

def related(items,heading_text='Related work'):
    return '<aside class="related"><h2>'+e(heading_text)+'</h2>'+linkset(items)+'</aside>'

def case_study(key):
    if key not in CASES:return ''
    question,intro,method,interpretation,to,link=CASES[key]
    if to.startswith('projects/') and to not in routes:to,link='projects','Explore all projects'
    html=f'<div class="case-note"><div class="kicker">Project notes</div><h2>{e(question)}</h2><p class="lead">{e(intro)}</p><div class="two-notes"><div><h3>How it works</h3><p>{e(method)}</p></div><div><h3>Reading the results</h3><p>{e(interpretation)}</p></div></div></div>'
    if key=='work-real-time-object-detection':
        html+='<div class="case-note evidence"><h2>Reading the bounding boxes</h2><p>These examples come from my related research report on autonomous vehicles. The number beside each label is a score for that prediction. A single frame cannot show tracking quality or processing speed.</p><div class="two-notes">'
        for fig,alt,caption in [(21,'Boxes around a fire engine and the crowd in front of it','The large truck box overlaps several smaller person boxes. The crowd makes it difficult to see where one person ends and the next begins.'),(22,'Truck, person and handbag labels in a second road scene','The driver is visible through a small window. Compare the tight box around the driver with the large box around the vehicle.')]:
            img='images/projects/detection-figure-'+str(fig)+'.jpg'
            w,h=(642,480) if fig==21 else (636,473)
            target=to+'/?page='+str(fig+20)+'#document'
            html+=f'<figure><img src="@/{img}" width="{w}" height="{h}" loading="lazy" alt="{e(alt)}"><figcaption>{a(target,"Figure "+str(fig)+" · Report page "+str(fig+20),"line-link")}<p>{e(caption)}</p></figcaption></figure>'
        html+='</div></div>'
    if key=='work-sales-performance-dashboard':
        html+='''<section class="sales-demo" aria-label="Sales data example"><div class="demo-head"><div><div class="kicker">Illustrative data</div><h3>May to June sales</h3></div>
        <label hidden>Region <select><option value="all">All regions</option><option value="east">East</option><option value="west">West</option></select></label></div>
        <table><thead><tr><th scope="col">Month</th><th scope="col">Orders</th><th scope="col">Avg. order</th><th scope="col">Revenue</th></tr></thead>
        <tbody><tr><th scope="row">May</th><td>200</td><td>₹800</td><td>₹1,60,000</td></tr>
        <tr><th scope="row">June</th><td>220</td><td>₹720</td><td>₹1,58,400</td></tr></tbody></table>
        <p role="status">Across both regions, orders rose by 10% while sales fell by 1%.</p><p class="note">This example uses fictional orders to explain the dashboard calculation. Revenue equals orders multiplied by average order value.</p></section>'''
    links=[(to,link)]
    if 'learning-environment' in key:links.append(('web-development','Web development'))
    elif to!='data-ai':links.append(('data-ai','Data analysis and AI'))
    links.append(('projects/#applied','All applied projects'))
    return wrap(html+related(links),'block rule')

def service_examples(key):
    if key=='writing':
        items=[('articles/6c55b144732d','AI agents explained','An accessible technology article for business readers.'),('samples/unpaid-care-work-india','Unpaid care work in India','An economics review comparing two ways to value time.'),('samples/autonomous-vehicle-object-detection','Object detection for vehicles','A technical report with annotated figures and model comparisons.')]
        return wrap(heading('Three ways I write about research','Selected writing','contact/?service=writing','Discuss a writing project')+'<div class="cols example-links">'+join(f'<div><h3>{a(u,t)}</h3><p>{sub}</p></div>' for u,t,sub in items)+'</div>','block rule')
    if key=='web':
        examples=[('projects/'+r['name'],repo_title(r)) for r in repos if r['name'] in ('mahesh-ganguly-portfolio','shinshutsu-innovations')]
        return wrap(heading('One portfolio, two screen sizes','Responsive design')+'''<div class="layout-study"><div class="devices">
        <img loading="lazy" width="1280" height="830" src="@/images/projects/site-desktop.jpg" alt="Desktop homepage with project and résumé links beside the portrait">
        <img loading="lazy" width="390" height="844" src="@/images/projects/site-mobile.jpg" alt="Mobile homepage with work links above the portrait"></div>
        <div><h3>Finding a work sample</h3><p>On a wide screen, visitors can open Projects or Articles from the main navigation. The portrait sits beside the introduction.</p><p>On a phone, the full navigation moves into a menu. The work and résumé links stay above the portrait so a visitor can open either without searching the menu.</p>'''+linkset(examples+[('projects/work-virtual-learning-environment','Virtual learning environment')])+'</div></div>','block rule')
    if key=='data':
        return wrap(heading('Explore the analysis','Project examples')+linkset([('projects/work-sales-performance-dashboard','Power BI sales dashboard'),('projects/work-real-time-object-detection','YOLOv5 object detection'),('projects/work-pm2-5-air-quality-forecasting','PM2.5 forecasting')]),'block rule')
    return ''

def sample_notes(r):
    key=r['id']
    if key not in SAMPLES:return '',''
    head,first,second,other=SAMPLES[key]
    note='<section class="sample-notes"><h2>'+e(head)+'</h2><p>'+e(first)+'</p><p>'+e(second)+'</p></section>'
    see=next((s for s in d['samples'] if s['id']==other and s['published']),None)
    links=[('samples/'+other,see['title'])] if see else []
    if key=='autonomous-vehicle-object-detection':links.append(('projects/work-real-time-object-detection','Real-time detection project'))
    links.append(('contact/?service=writing','Discuss a writing project'))
    return note,related(links,'Continue reading')

def page(route,title,body,desc='',image='images/soumi-ganguly.webp',schema=None):
    level=len(route.split('/')) if route else 0
    prefix='../'*level or './'
    url=domain+'/'+(route+'/' if route else '')
    desc=desc or pages.get(route,{}).get('desc') or title+' by Soumi Ganguly'
    if route in META:title,desc=META[route]
    profile={'@type':'Person','@id':domain+'/#person','name':'Soumi Ganguly','jobTitle':'Technical Content Writer and Data Analyst','url':domain+'/','email':email,'image':domain+'/images/soumi-ganguly.webp','sameAs':list(links.values())[:4],'knowsLanguage':['English','Bengali','Hindi']}
    structured=graph(route,title,url,desc,image,profile,schema)
    meta=json.dumps(structured,ensure_ascii=False).replace('<','\\u003c')
    full=title+' | Soumi Ganguly' if 'Soumi Ganguly' not in title else title
    content=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}"><meta name="author" content="Soumi Ganguly">
<meta property="og:title" content="{e(full)}"><meta property="og:type" content="{'article' if route.startswith('articles/') else 'website'}"><meta property="og:url" content="{url}"><meta property="og:image" content="{domain}/{e(image.lstrip('/'))}"><meta property="og:description" content="{e(desc)}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#124d41"><link rel="alternate" type="application/feed+json" href="@/feed.json"><link rel="icon" href="@/favicon.svg" type="image/svg+xml">
<link rel="preload" href="@/fonts/manrope-500.woff" as="font" type="font/woff" crossorigin><link rel="stylesheet" href="@/site.css">
<script>try{{if(localStorage.getItem('sg-mode')==='dark')document.documentElement.dataset.theme='dark'}}catch{{}}</script>
<script type="application/ld+json">{meta}</script><script defer src="@/site.js"></script><script defer src="@/guide.js"></script></head>
<body>{header(route)}<main id="main">{body}</main>{footer(route)}</body></html>'''
    assert route not in routes
    routes[route]=image.lstrip('/')
    target=OUTPUT/route/'index.html'
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(content.replace('href="@/','href="'+prefix).replace('src="@/','src="'+prefix),encoding='utf-8')
def titlebar(name,sub,label='',extra=''):
    return wrap(f'<div class="kicker">{e(label or "Soumi Ganguly")}</div><h1>{e(name)}</h1><p class="lead">{e(sub)}</p>{extra}','intro')
def faq(route,count=20):
    rows=pages[route]['faqs'][:count]
    return wrap('<div class="split"><h2>Common questions</h2><div class="accord">'+join(f'<details><summary>{e(q)}</summary><p>{e(ans)}</p></details>' for q,ans in rows if q and ans)+'</div></div>','block rule') if rows else ''
def menu(keys):
    return '<div class="links">'+join(a(k,e(names[k]),'line-link') for k in keys)+'</div>'
def searchbar(label,groups=()):
    return f'''<div class="tools"><label class="search">{icon("search")}<input type="search" placeholder="Search {label}" aria-label="Search {label}"></label>
    {('<label class="select"><select aria-label="Filter '+label+'"><option value="">All '+label+'</option>'+join('<option>'+e(k)+'</option>' for k in groups)+'</select></label>') if groups else ''}
    <span class="count" aria-live="polite"></span></div>'''
def collection(label,content,groups=(),cl='grid',limit=9):
    return f'''<div class="collection" data-limit="{limit}">{searchbar(label,groups)}<div class="{cl}">{content}</div>
    <div class="empty" hidden>No matches. <button class="reset line-link">Clear filters</button></div><button class="btn ghost more" hidden>Show more</button></div>'''
def cover(path):return '<div class="cover">'+pic(path)+'</div>'
def card(url,title,img,meta,text='',tags=(),group='',keys=''):
    return f'''<article class="card" data-group="{e(group)}" data-key="{e(keys)}">{cover(img)}
    <div class="meta">{e(meta)}</div><h3>{a(url,e(title))}</h3>'''+(f'<p>{e(text)}</p>' if text else '')+(taglist(tags) if tags else '')+'</article>'

def artlink(r):
    slug=r.get('readerId')
    return 'articles/'+slug if slug in docs else r['url']
def publisher(r):
    if r.get('source')!='Medium':return r.get('source') or r.get('publisher','')
    for check,name in [('towards-data-engineering','Towards Data Engineering'),('plainenglish.io','AI in Plain English'),('startup-insider','Startup Insider'),('towardsai.net','Towards AI'),('towardsdeeplearning','Towards Deep Learning'),('codetodeploy','CodeToDeploy')]:
        if check in r['url']:return name
    return 'Medium'
def article_row(r):
    byline='<span>With '+e(r['coauthor'])+'</span>' if r.get('coauthor') else ''
    return f'''<article class="story" data-group="{e(r.get('source') or r.get('publisher'))}"><div class="journal"><b>{e(publisher(r))}</b><time>{day(r.get('date'))}</time></div>
    <div><h3>{a(artlink(r),e(r['title']))}</h3>{byline}</div>
    <span class="read">{'Read article' if r.get('readerId') in docs else 'Read original'}</span></article>'''
def project_card(r):
    return card('projects/'+r['slug'],r['name'],r['image'],r['category'],r['text'],r['tech'],r['category'])
def repo_title(r):
    overrides={'shinshutsu-innovations':'Shinshutsu Innovations','portfolio':'Soumi Ganguly Portfolio','AIRBNB-REVIEW-ACTIVITY':'Airbnb Review Activity','Speed-Deteection':'Speed Detection','python_backend':'Python Backend','mahesh-ganguly-portfolio':'Mahesh Ganguly Portfolio'}
    return overrides.get(r['name'],re.sub('[-_]+',' ',r['name']))
def repo_slug(name):
    return 'projects/'+('repo-' if any(x['slug']==name for x in d['projects']) else '')+name
def repo_row(r):
    return f'''<article class="repo" data-group="{e(r.get('language') or "Other")}" data-key="{e(r['name']+' '+' '.join(r.get('topics') or []))}">{icon('github')}
    <div><h3>{a(repo_slug(r['name']),e(repo_title(r)))}</h3><span>{e(r.get('language') or 'GitHub')} · {day(r.get('created_at'))}</span></div></article>'''
def sample_card(r):
    return card('samples/'+r['id'],r['title'],r['image'],r['category']+' · '+str(r['pages'])+' pages',r['text'],group=r['category'],keys=r['tools'])
def joblist(section,short=False):
    result=''
    for x in p[section]:
        extra='' if short else '<details><summary>Details</summary>'+bullets(x['bullets'])+'</details>'
        result+=f'''<article><div>{e(x['date'])}<small>{e(x['mode'])}</small></div><div><h3>{e(x['title'])}</h3><p>{e(x['text'])}</p>{extra}</div></article>'''
    return '<div class="timeline">'+result+'</div>'
def skills():
    return '<div class="skillset">'+join('<div><h3>'+e(name)+'</h3>'+taglist(items)+'</div>' for name,items in d['skills'].items())+'</div>'
def unis():
    return wrap(heading('Student research support')+'<p class="lead">I support students in the UK, USA and Kuwait. These universities identify where students study. Their inclusion does not imply a partnership or endorsement.</p><details class="unis"><summary>View universities</summary><div>'+join(pic(x['logo'],x['name']) for x in data('universities'))+'</div></details>','block rule')
def tools():
    return '<div class="tool-logos">'+join('<div>'+pic(d['icons'][k])+e(k)+'</div>' for k in ('Python','R','SQL','Power BI','Tableau','IBM SPSS','Excel','PyTorch'))+'</div>'
def home():
    body=wrap(f'''<div class="hero-copy">
    <div class="status"><span></span>Available for freelance work</div>
    <h1>Soumi <i>Ganguly<svg viewBox="0 0 320 18" preserveAspectRatio="none" aria-hidden="true"><path d="M3 15 Q125 -5 317 9 Q166 1 72 16 Q146 5 235 7 Q100 6 3 17Z" fill="currentColor" stroke="currentColor" stroke-width="1.4"/></svg></i></h1>
    <div class="roles">Technical Writer <b>·</b> Data Analyst <b>·</b> Web Developer</div>
    <p>I turn complex ideas into clear technical content, uncover patterns in data, and build websites that are easy to use.</p>
    <div class="actions">{a('projects',icon('grid')+'View my work','btn')}{a('resume',icon('file')+'View résumé','btn ghost')}</div>
    <div class="social-line">{socials()}<span class="location">{icon('pin')}Howrah, India</span></div>
    </div>{portrait()}''','hero')
    pubs={r['source']:r['url'] for r in articles if r.get('source')}
    logos=[('Hindustan Times','ht','Hindustan Times'),('Medium','med',icon('medium')+'Medium'),('The Week','week','THE WEEK'),('Towards AI','towards','Towards <b>AI</b>'),('ZNetwork','znet','<i>Z</i>Network')]
    pubs['Medium']=links['Medium']
    pubs['Towards AI']=next(r['url'] for r in articles if publisher(r)=='Towards AI')
    body+=wrap('<span class="press-label">Published in</span><div class="mastheads">'+join(a(pubs[n],label,cl) for n,cl,label in logos)+'</div>','press')
    body+=wrap(heading('Selected <i>projects</i>','Portfolio','projects','All projects')+
        '<div class="grid">'+join(project_card(d['projects'][i]) for i in (0,4,2))+'</div><div class="latest"><h3>Latest on GitHub</h3><div class="repos">'+join(repo_row(x) for x in repos[:3])+'</div></div>')
    body+=wrap(heading('Recent <i>articles</i>','Published writing','articles','All articles')+join(article_row(r) for r in articles[:4]),'block tint')
    body+=wrap(heading('What I <i>do</i>','Expertise','services','All services')+'<div class="grid scope">'+join(f'<article>{icon(i)}<h3>{a(slugs[k],title)}</h3><p>{e(services[k]["text"])}</p></article>' for k,i,title in [('writing','pen','Technical writing'),('data','chart','Data analysis & AI'),('web','code','Web development')])+'</div>'+tools())
    body+=wrap('<div class="split"><div><div class="kicker">About me</div><h2>Writing, research<br>and <i>technology.</i></h2></div><div><p class="lead">I’ve spent more than four years writing about technology, business and research. My training in computer science helps me explain how the systems I write about actually work.</p><p>I work in English, Bengali and Hindi with clients in India and abroad.</p>'+menu(['about','experience','education'])+'</div></div>','block tint')
    body+=wrap(heading('Client <i>reviews</i>','Feedback','reviews','All reviews')+'<div class="quotes">'+join(review_item(reviews[i]) for i in (0,5))+'</div>')
    body+=faq('',5)
    page('','Soumi Ganguly | Technical Writer, Data Analyst & Web Developer',body,'Technical content writing, research, data analytics, AI and web development by Soumi Ganguly in Howrah, India. Read published articles and explore projects.')
def review_item(r):
    return f'''<figure class="quote" data-group="{e(r['service'])}"><span>{e(r['project'])}</span><blockquote>“{e(r['quote'])}”</blockquote><figcaption><b>{e(r['name'])}</b> · {e(r['country'])}<small>{e(r['service'])}</small></figcaption></figure>'''

home()

def project_details():
    text={
        'shinshutsu-innovations':'A company website for Shinshutsu Innovations, with a Pangwyn product page, a client portal and a React front end backed by FastAPI.',
        'portfolio':'My portfolio of technical writing, research and development, with searchable samples and links to published work.',
        'mahesh-ganguly-portfolio':'A personal website presenting Mahesh Ganguly’s work and publications.',
        'AIRBNB-REVIEW-ACTIVITY':'An analysis of Airbnb review activity and how reviews are distributed across listings.',
        'Cardiovascular-Risk-Using-Wearable-Device-Data':'An exploration of cardiovascular risk using observations recorded by wearable devices.',
        'Physiological-Signals-from-Wearable-Devices':'A notebook exploring patterns in physiological signals collected with wearable devices.',
        'Speed-Deteection':'A Python project for detecting speed.',
        'Time-Series-Analysis-of-PM2.5-Levels-in-London':'An analysis of how fine particulate matter levels in London change over time.',
        'A-Comparative-Analysis-of-ARIMA-and-Random-Forest-Models':'A comparison of forecasts from a statistical time-series model and a tree-based model.',
        'Detection-of-Fake-News-Using-Hybrid-NLP-and-ML':'An investigation of how natural language processing and machine learning can help identify misleading news.',
        'EventbyVybe':'The front end of the EventbyVybe website.',
        'python_backend':'A collection of Python backend code.'}
    allcards=''
    directory=[]
    for r in repos:
        key=r['name']
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',key) or key in ('.','..'):continue
        slug=repo_slug(key)
        name=repo_title(r)
        img='images/projects/'+{'Cardiovascular-Risk-Using-Wearable-Device-Data':'cardiovascular-risk','Speed-Deteection':'speed-detection'}.get(key,key)+'.webp'
        if key=='shinshutsu-innovations':img='images/services/mobile.webp'
        if not (OUTPUT/img).is_file():img='images/services/web.webp' if r.get('language')=='HTML' else 'images/services/software.webp'
        desc=r.get('description')
        if not desc or desc.strip().lower()=='website':desc=text.get(key,'Explore the project files and commit history in the public repository.')
        tags=[r.get('language')]+(['React','FastAPI'] if key=='shinshutsu-innovations' else [])+(r.get('topics') or [])+(['Fork'] if r.get('fork') else [])+(['Archived'] if r.get('archived') else [])
        actions=a(r['html_url'],icon('github')+'View on GitHub','btn')
        demo=r.get('homepage')
        if key=='mahesh-ganguly-portfolio':demo='https://maheshganguly.com/'
        if demo and safe_url(demo):actions+=a(demo,'Visit website','btn ghost')
        date=day(r.get('created_at'))
        directory.append((slug,name))
        allcards+=card(slug,name,img,'GitHub · '+date,desc,tags[:4],r.get('language') or 'Other',key+' '+' '.join(r.get('topics') or []))
        info=taglist(tags)+f'<p class="stamp">Created {date}'+(' · Last push '+day(r['pushed_at']) if r.get('pushed_at') else '')+'</p>'
        body=detail('Projects','projects',name,desc,img,info,actions)
        ref=REPO_LINKS.get(key)
        if ref:
            body+=wrap(related([ref,('data-ai','Data analysis and AI services')]),'block rule')
        elif r.get('language') in ('HTML','JavaScript','TypeScript','CSS') or key in ('portfolio','shinshutsu-innovations','mahesh-ganguly-portfolio'):
            body+=wrap(related([('web-development','How I design responsive websites'),('projects/work-virtual-learning-environment','Virtual learning environment')]),'block rule')
        page(slug,name,body,desc,img,{'@type':'SoftwareSourceCode','name':name,'codeRepository':r['html_url']})
    for r in d['projects']:
        body=detail('Projects','projects',r['name'],r['text'],r['image'],taglist(r['tech']),a('contact/?service=data' if 'Web' not in r['category'] else 'contact/?service=web','Discuss a similar project','btn'),r['category'])
        directory.append(('projects/'+r['slug'],r['name']))
        page('projects/'+r['slug'],r['name'],body+case_study(r['slug']),r['text'],r['image'],{'@type':'CreativeWork','name':r['name']})
    body=titlebar('Projects','Explore my public repositories and a selection of projects in machine learning, analytics and web development.','Portfolio','<div class="links">'+a('#github','GitHub repositories','line-link')+a('#applied','Applied projects','line-link')+a('projects/work-real-time-object-detection','Real-time object detection','line-link')+a('projects/work-sales-performance-dashboard','Sales dashboard','line-link')+'</div>')
    body+=wrap('<div id="github">'+heading('GitHub repositories','Latest first',links['GitHub'],'GitHub profile')+collection('repositories',allcards,sorted({r.get('language') or 'Other' for r in repos}),limit=6)+'</div>')
    body+=wrap('<div id="applied">'+heading('Applied projects')+collection('projects',join(project_card(x) for x in d['projects']),sorted({x['category'] for x in d['projects']}))+'</div>','block rule')+faq('projects')
    page('projects','Projects & GitHub repositories',body,schema=itemlist(directory))

def detail(parent,route,title,desc,img,info,actions,label='GitHub project'):
    return wrap(f'''<div class="detail"><div>{a(route,'All '+parent.lower(),'line-link')}<div class="kicker">{e(label)}</div><h1>{e(title)}</h1><p class="lead">{e(desc)}</p>{info}<div class="actions">{actions}</div></div>{pic(img,title,'detail-img',False)}</div>''')

def publication_pages():
    body=titlebar('Articles & publications','My writing on AI, data science, technology and international affairs, including work co-authored with Mahesh Ganguly.','Writing archive','<div class="links">'+a(links['Medium'],'Medium profile','line-link')+a(links['Muck Rack'],'Muck Rack','line-link')+a('writing/#samples','Research samples','line-link')+'</div>')
    body+=wrap('<nav class="topic-nav" aria-label="Featured articles"><b>Explore by topic</b>'+linkset([('articles/16034ed1469d','Small language models'),('articles/6c55b144732d','AI agents'),('articles/5447ed68efca','Synthetic data'),('articles/0d095ca062a2','India and BRICS')])+'</nav>'+collection('publications',join(article_row(x) for x in articles),sorted({x['source'] for x in articles}),cl='stories',limit=10)+
        '<p class="note">Related coverage · '+a('https://www.brics-info.org/3954688a93f0008a70bacf1e7efc9eaf/','BRICS Info','line-link')+'</p>')
    page('articles','Articles & publications',body,schema=itemlist([(artlink(x),x['title']) for x in articles]))
    for r in articles:
        rid=r.get('readerId')
        if rid not in docs:continue
        doc=docs[rid]
        blocks=[]
        hero=r['image'].lstrip('/')
        seen=False
        sections=[]
        title=r['title']
        if rid=='fce5c2d7e548' and title.endswith('…'):title=doc['blocks'][0]['text']
        for bi,el in enumerate(doc['blocks']):
            t=el['text']
            if el['kind']=='image':
                if '/_/stat?' in t or 'tracking' in t or not safe_url(t):continue
                if not seen:
                    seen=True
                    blocks.append(pic(hero,'','reader-cover',False))
                elif urlsplit(t).hostname in ('miro.medium.com','cdn-images-1.medium.com'):
                    blocks.append(f'<img class="optional" src="{e(t)}" loading="lazy" alt="{e(el.get("alt",""))}" referrerpolicy="no-referrer">')
                continue
            if 'originally published in' in t.lower() or t.startswith('Originally published at') or ' '.join(t.split()) in (' '.join(title.split()),' '.join(r['title'].split())):continue
            if ' '.join(t.lower().split()).rstrip(':')=='before you go' or t.lower().startswith('thank you for being a part of the'):
                blocks.extend('<p>'+e(b['text'])+'</p>' for b in doc['blocks'][bi:] if b['text'].startswith('Disclosure:'))
                break
            if rid=='6c55b144732d' and bi==1:continue
            is_heading=(el['kind']=='h2' and len(t)<160) or (rid=='6c55b144732d' and bi in (4,11,20,28,35,41))
            if is_heading:
                anchor='section-'+str(len(sections)+1)
                sections.append(a('#'+anchor,e(t)))
                blocks.append(f'<h2 id="{anchor}">{e(t)}</h2>')
            else:blocks.append('<p>'+e(t)+'</p>')
        original=a(r['url'],'Read the original','line-link')
        extra=''
        if rid in LEADS:
            q,answer=LEADS[rid]
            extra=f'<section class="sample-notes"><h2>{e(q)}</h2><p>{e(answer)}</p></section>'
        if len(sections)>1:
            extra+='<details class="contents"><summary>In this article</summary><ol>'+join('<li>'+t+'</li>' for t in sections)+'</ol></details>'
        search,summary,other=READING.get(rid,(title,r.get('excerpt') or title,None))
        more=[]
        if other in docs:more.append(('articles/'+other,READING[other][0]))
        more.append(('writing','Technical writing samples and services'))
        coauthor=r.get('coauthor') or ('Mahesh Ganguly' if rid=='0d095ca062a2' else '')
        byline='Soumi Ganguly'+(' and '+coauthor if coauthor else '')
        body=wrap(f'''<article class="reader">{a('articles','All articles','line-link')}<div class="kicker">{e(publisher(r))}</div><h1>{e(title)}</h1>
        <div class="byline">{e(byline)} · {day(r['date'])} · {max(1,round(len(' '.join(blocks).split())/210))} min read {original}</div>
        {extra}<div class="prose">{join(blocks)}</div><div class="actions">{original}{a('articles','All articles','line-link')}</div>{related(more,'Continue reading')}</article>''')
        authors=[{'@id':domain+'/#person'}]
        if coauthor:authors.append({'@type':'Person','name':coauthor})
        schema={'@type':'Article','headline':title,'datePublished':r['date'],'author':authors,'isBasedOn':r['url'],'publisher':{'@id':domain+'/#person'}}
        page('articles/'+rid,search,body,summary,hero,schema)

def services_pages():
    body=titlebar('Services','I write technical content, analyse data and build digital tools. Explore the work involved in each service and the deliverables we can agree on.','Work with me')
    body+=wrap('<nav class="topic-nav" aria-label="Choose a service"><b>Browse services</b>'+linkset([(v,names[v]) for v in slugs.values()])+'</nav>','service-menu')
    rows=''
    for k,r in services.items():
        u=slugs.get(k,'contact/?service='+quote(r['title']))
        rows+=f'''<article id="solution-{k}" class="service">{pic(r['image'])}<div><h2>{e(r['title'])}</h2><p>{e(r['text'])}</p><details><summary>Scope and deliverables</summary><h3>Scope</h3>{bullets(r['scope'])}<h3>Deliverables</h3>{bullets(r['results'])}<p>{e(r['process'])}</p>{taglist(r['tools'])}</details>
        {a(u,'Explore service' if k in slugs else 'Discuss this service','line-link')}</div></article>'''
    body+=wrap(rows)+research_links()
    body+=wrap(heading('Project planning')+'<p>These options depend on your brief. My current skills and published work are listed on the About and Projects pages.</p><div class="accord plans">'+join('<details><summary>'+title+'</summary><div class="cols">'+join('<div><h3>'+e(x['title'])+'</h3>'+bullets(x['bullets'])+'</div>' for x in p[key])+'</div></details>' for key,title in [('industries','Industry applications'),('options','Technology options')])+'</div>')
    page('services','Services',body+faq('services'))
    for k,slug in slugs.items():
        info=pages[slug]
        r=services[k]
        actions=a('contact/?service='+k,'Discuss a project','btn')
        if k=='writing':actions+=a('#samples','Writing samples','btn ghost')
        elif k in ('web','data','crm'):actions+=a('projects','View projects','btn ghost')
        intro=info['intro']
        if k=='writing':intro='I’m a freelance technical writer based in Howrah, India. I write software documentation, AI explainers and research reports for teams in India, the UK, the US and beyond. I also provide academic writing support and SEO content.'
        if k=='web' and any(x['name']=='mahesh-ganguly-portfolio' for x in repos):
            actions+=a('projects/mahesh-ganguly-portfolio','Mahesh Ganguly portfolio','line-link')
        service_name={'writing':'Freelance technical writing','web':'Website development','data':'Data analysis & machine learning'}.get(k,names[slug])
        body=detail('Services','services',service_name,intro,r['image'],'',actions,'Services')
        body+=service_examples(k)
        if k=='writing':body+=sample_section()
        body+=wrap(heading('What’s included')+f'''<div class="cols"><div><h3>Scope</h3>{bullets(r['scope'])}</div><div><h3>Deliverables</h3>{bullets(r['results'])}</div><div><h3>Process</h3><p>{e(r['process'])}</p></div></div>'''+taglist(r['tools']),'block rule')
        if k in ('writing','data'):body+=research_links()
        body+=faq(slug)
        page(slug,names[slug]+' services',body,image=r['image'])
    for slug,img in [('academic-research-support','writing'),('dissertation-thesis-support','research-feature'),('student-data-analysis','data'),('international-services','web')]:
        info=pages[slug]
        src='images/services/'+img+'.webp'
        body=detail('Services','services',names[slug],info['intro'],src,'',a('contact','Discuss your brief','btn'),'Remote collaboration' if slug=='international-services' else 'Research guidance')
        if info['points']:body+=wrap('<div class="split"><h2>How I can help</h2>'+bullets(info['points'])+'</div>','block rule')
        body+=wrap('<div class="cols">'+join('<div><h3>'+e(x['title'])+'</h3><p>'+e(x['text'])+'</p></div>' for x in info['topics'])+'</div>','block tint')
        if slug=='academic-research-support':body+=unis()
        body+=wrap(heading('Related work')+menu(['writing','data-ai','projects','glossary']))+faq(slug)
        page(slug,names[slug],body,image=src)
def research_links():
    return wrap(heading('Research support')+menu(['academic-research-support','dissertation-thesis-support','student-data-analysis','international-services']),'block tint')
def sample_section():
    samples=[r for r in d['samples'] if r['published']]
    for r in samples:
        notes,next_read=sample_notes(r)
        info=f'''<div class="reader sample">{a('writing/#samples','All writing samples','line-link')}
        <div class="kicker">{e(r['category'])}</div><h1>{e(r['title'])}</h1><p class="lead">{e(r['text'])}</p>
        {taglist([t.strip() for t in r['tools'].split(',')])}
        {notes}<div class="pdf-reader" id="document" data-file="{e(r['asset'].lstrip('/'))}">
        <div class="pdf-controls"><button disabled class="prev">Previous</button><label>Page <input type="number" disabled value="1" min="1"> <span aria-live="polite">of {r['pages']}</span></label><button disabled class="next">Next</button></div>
        <div class="paper"><canvas role="img" aria-label="First page of {e(r['title'])}"></canvas></div>
        <p class="notice" role="status">Loading document…</p></div>
        <p class="note">For an accessible text version, {a('contact','contact me','line-link')}.</p>{next_read}</div>'''
        page('samples/'+r['id'],r['title'],wrap(info),r['text'],r['image'],{'@type':'CreativeWork','name':r['title'],'genre':r['category']})
    return wrap('<div id="samples">'+heading('Writing samples','Research & documentation')+collection('samples',join(sample_card(r) for r in samples),sorted({x['category'] for x in samples}))+'</div>','block rule')

def profile_pages():
    body=wrap(f'''<div class="detail about"><div><div class="kicker">About me</div><h1>I’m Soumi <i>Ganguly.</i></h1>
    <p class="lead">I’m a technical content writer and data analyst based in Howrah, West Bengal, India. I’ve spent more than four years writing about technology, research and business.</p>
    <p>My background in computer science shapes the way I work. When I write about a model, I want to know what the data actually shows. When I build a website, I start with what someone needs to do on it.</p>
    <p>My writing covers AI, data science, healthcare, economics and international affairs. I also work on web applications, custom CRM systems, digital marketing and social media branding.</p>
    <p>I work in English, Bengali and Hindi.</p>
    {menu(['experience','education','resume'])}</div>{pic('images/soumi-ganguly.webp','Soumi Ganguly','detail-img',False)}</div>''')
    body+=wrap(heading('Skills & tools')+skills()+tools(),'block rule')+faq('about')
    page('about','About Soumi Ganguly',body)
    cert='<div class="accord">'+join('<details><summary>'+e(x['title'])+'</summary>'+bullets(x['bullets'])+'</details>' for x in p['certificates'])+'</div>'
    for slug in ['experience','education']:
        body=titlebar(names[slug],pages[slug]['intro'],'Background',menu(['about','education' if slug=='experience' else 'experience','resume']))+wrap(joblist(slug))
        if slug=='education':body+=wrap('<div class="split"><h2>Certifications</h2>'+cert+'</div>','block rule')
        page(slug,names[slug],body+faq(slug))
    body=titlebar('Soumi Ganguly','Technical Content Writer · Data Analyst · Web Developer','Résumé',f'''<p>Howrah, West Bengal, India · {a('mailto:'+email,email,'line-link')} · {a('tel:+919477304172','+91 94773 04172')}</p>
    <p>English, Bengali and Hindi</p><div class="actions"><button class="btn print">{icon('file')}Print or save PDF</button>{a('contact','Discuss an opportunity','btn ghost')}</div>''')
    body+=wrap(heading('Experience',link='experience',linktext='Role details')+joblist('experience',True))
    body+=wrap(heading('Education',link='education',linktext='Course details')+joblist('education',True)+taglist([x['title'] for x in p['certificates']]),'block rule')+wrap(heading('Skills')+skills(),'block rule')
    page('resume','Résumé',f'<div class="resume">{body}</div>')
    page('reviews','Client reviews',titlebar('Client reviews','Feedback from writing, research, technology and design projects.','Working together')+wrap(collection('reviews',join(review_item(x) for x in reviews),sorted({x['service'] for x in reviews}),cl='quotes',limit=8)))
    glossary=join(f'''<article id="{x['id']}" data-group=""><h3>{e(x['title'])}</h3><p>{e(x['text'])}</p>{a(x['link'],e(names[x['link']]),'line-link')}</article>''' for x in p['glossary'])
    page('glossary','Glossary',titlebar('Glossary','A short guide to the terms I use in my writing and projects.','Reference')+wrap(collection('terms',glossary,cl='cols glossary',limit=100)))
def contact():
    form=f'''<div class="split contact"><div><div class="kicker">Contact</div><h1>Let’s talk.</h1><p class="lead">Tell me about your project, who it’s for and when you need it.</p>
    <div class="contact-links">{a('mailto:'+email,icon('mail')+email)}{a('tel:+919477304172',icon('phone')+'+91 94773 04172')}{a(links['WhatsApp'],icon('whatsapp')+'WhatsApp')}<p>{icon('pin')}Howrah, West Bengal, India</p></div>
    <p>I work remotely with clients in India and abroad, in English, Bengali and Hindi.</p>{socials()}<button class="copy line-link">{icon('copy')} Copy email</button></div>
    <form class="brief"><div class="couple"><label>Your name<input name="name" autocomplete="name" required minlength="2" maxlength="100"></label><label>Your email<input name="email" autocomplete="email" type="email" required maxlength="254"></label></div>
    <label>What can I help with?<span class="select"><select name="service">{join('<option>'+e(x)+'</option>' for x in p['enquiries'])}</select></span></label>
    <label>Project brief<textarea required name="message" rows="6" minlength="8" maxlength="5000" placeholder="Goals, deliverables and preferred deadline"></textarea></label>
    <button class="template line-link" type="button">Add a brief template</button><button type="submit" class="btn">{icon('mail')}Open email draft</button>
    <p class="note" role="status">This opens your email app. Review your draft and send it there.</p></form></div>'''
    page('contact','Contact Soumi Ganguly',wrap(form)+faq('contact'))
def files():
    (OUTPUT/'technical-writing').mkdir(exist_ok=True)
    (OUTPUT/'technical-writing/index.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Technical writing | Soumi Ganguly</title><link rel="canonical" href="'+domain+'/writing/"><meta http-equiv="refresh" content="0;url=../writing/"></head><body><a href="../writing/">Go to technical writing</a></body></html>')
    (OUTPUT/'404.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | Soumi Ganguly</title></head><body style="background:#fdfcf8;color:#134d43;text-align:center;padding:12vh 5%;font:1.25rem Georgia"><h1>Page not found</h1><a style="color:inherit" href="/">Return to Soumi Ganguly’s portfolio</a></body></html>')
    root='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
    for withimg in [True,False]:
        lines=[]
        for slug,img in routes.items():
            url=domain+'/'+(slug+'/' if slug else '')
            image='<image:image><image:loc>'+e(domain+'/'+img)+'</image:loc></image:image>' if withimg else ''
            lines.append('<url><loc>'+e(url)+'</loc>'+image+'</url>')
        (OUTPUT/('image-sitemap.xml' if withimg else 'sitemap.xml')).write_text(root+'\n'.join(lines)+'\n</urlset>\n')
    (OUTPUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {domain}/sitemap.xml\nSitemap: {domain}/image-sitemap.xml\n')
    (OUTPUT/'llms.txt').write_text('# Soumi Ganguly\n\nTechnical content writer, data analyst and web developer in Howrah, India.\n\n'+join(f'- [{label}]({domain}/{slug}/)\n' for slug,label in names.items() if slug))
    (OUTPUT/'feed.json').write_text(json.dumps({'version':'https://jsonfeed.org/version/1.1','title':'Soumi Ganguly | Published work','home_page_url':domain+'/articles/','feed_url':domain+'/feed.json','items':[{'id':r['url'],'url':r['url'],'title':r['title'],'content_text':r.get('excerpt') or r['title']} for r in articles]},ensure_ascii=False))
project_details()
publication_pages()
services_pages()
profile_pages()
contact()
files()
print(f'{len(routes)} pages, {len(articles)} publications, {len(repos)} public repositories, {len(d["samples"])} samples')

