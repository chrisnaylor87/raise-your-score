from pathlib import Path
from html import escape
from datetime import date
import json, shutil, re, yaml
from markdown_it import MarkdownIt
from nh3 import ALLOWED_ATTRIBUTES, Cleaner
ROOT=Path(__file__).parent; OUT=ROOT/'_site'; BASE='https://raiseyourscore.co.uk'; md=MarkdownIt('commonmark',{'html':True})
article_html = Cleaner(
    allowed_classes={'div': {'sources'}, 'p': {'do'}},
    attributes={**ALLOWED_ATTRIBUTES, '*': {'title'}},
    url_schemes={'http', 'https', 'mailto', 'tel'},
    link_rel=None,
)
def e(x): return escape(str(x),quote=True)
def url(a): return '/hub/'+a['slug']+'/'
def dt(x): return date.fromisoformat(str(x)).strftime('%-d %B %Y')
def readtime(a): return max(1, (len(re.findall(r'\b\w+\b',re.sub('<[^>]+>','',a['body'])))+199)//200)
def meta(n,v,prop=False): return f'<meta {"property" if prop else "name"}="{e(n)}" content="{e(v)}">'
def write(path,s): p=OUT/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s,encoding='utf-8')
def template(n,**kw):
 s=(ROOT/'templates'/f'{n}.html').read_text(); return re.sub(r'@@([A-Z]+)@@',lambda m:kw[m[1]],s)
articles=[]
for p in sorted((ROOT/'articles').glob('*.md')):
 _,front,body=p.read_text().split('---',2); a=yaml.safe_load(front); a['body']=body; a['published']=str(a['published']); a['updated']=str(a.get('updated') or a['published']); date.fromisoformat(a['published']); date.fromisoformat(a['updated']);
 if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',a['slug']) or a['slug']=='editorial-policy': raise ValueError('Invalid slug '+a['slug'])
 articles.append(a)
assert len({a['slug'] for a in articles})==len(articles)
articles.sort(key=lambda a:(a['published'],a['slug']),reverse=True)
featured=next((a for a in articles if a.get('featured')),articles[0]); others=[a for a in articles if a!=featured]
def cards(items):
 return '<div class="hub-cards">'+''.join(f'<article class="hub-card"><span class="eyebrow">{e(a["category"])}</span><h3>{e(a["title"])}</h3><p>{e(a["summary"])}</p><a href="{url(a)}" aria-label="Read: {e(a["title"])}">Read article →</a></article>' for a in items)+'</div>'
def feature(tag):
 a=featured; month=date.fromisoformat(a['published']).strftime('%B %Y') if not a.get('feature_label') else a['feature_label']; return f'<article class="hub-feature"><span class="eyebrow">Featured article · {e(month)}</span><{tag}>{e(a["title"])}</{tag}><p>{e(a["summary"])}</p><p class="article-meta">By {e(a["author"])} · {readtime(a)} min read</p><a class="btn" href="{url(a)}" aria-label="Read: {e(a["title"])}">Read article →</a></article>'
if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(ROOT/'static',OUT)
write('index.html',template('home',FEATURE=feature('h3'),CARDS=cards(others[:3])))
write('hub/index.html',template('hub',FEATURE=feature('h2'),CARDS=cards(others)))
for a in articles:
 u=BASE+url(a); title=a['title']; desc=a['description']; image=BASE+'/og-image.png'; metadata=meta('description',desc)+f'<link rel="canonical" href="{u}">'+meta('author',a['author'])
 for n,v in {'og:title':title,'og:description':desc,'og:url':u,'og:image':image,'article:published_time':a['published'],'article:modified_time':a['updated'],'article:section':a['category']}.items(): metadata+=meta(n,v,True)
 for n,v in {'twitter:title':title,'twitter:description':desc,'twitter:image':image}.items(): metadata+=meta(n,v)
 schema={'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'url':u,'mainEntityOfPage':u,'datePublished':a['published'],'dateModified':a['updated'],'author':{'@type':'Person' if a['author']!='Raise Your Score' else 'Organization','name':a['author']},'publisher':{'@type':'Organization','name':'Raise Your Score'},'image':image,'inLanguage':'en-GB','articleSection':a['category']}
 schema='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')+'</script>'
 article=f'<article class="article"><span class="eyebrow">{e(a["category"])}'+(f' · {e(a["feature_label"])}' if a.get('feature_label') else '')+f'</span><h1>{e(title)}</h1><p class="lede">{e(a.get("lede") or a["summary"])}</p><p class="article-meta">By {e(a["author"])} · Published <time datetime="{a["published"]}">{dt(a["published"])}</time> · Last updated {dt(a["updated"])} · {readtime(a)} min read</p>'+article_html.clean(md.render(a['body']))+'</article>'
 related=sorted([b for b in articles if b!=a],key=lambda b:(b==featured,b['category']==a['category'],b['published']),reverse=True)[:3]
 write(url(a).strip('/')+'/index.html',template('article',TITLE=e(a.get('seo_title') or title+' | Raise Your Score'),META=metadata,SCHEMA=schema,ARTICLE=article,CARDS=cards(related)))
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{u}</loc></url>' for u in ['/','/hub/','/hub/editorial-policy/'])+''.join(f'<url><loc>{BASE}{url(a)}</loc><lastmod>{a["updated"]}</lastmod></url>' for a in articles)+'</urlset>')
print(f'Built {len(articles)} articles')
