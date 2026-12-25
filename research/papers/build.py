"""Generate an HTML research archive. Only the public Zenodo PDFs are downloaded."""
import argparse, datetime, hashlib, html, json, subprocess
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('--base',default='https://aroushanio.github.io/research')
parser.add_argument('--preview',action='store_true',help='Link to Zenodo without downloading files')
args=parser.parse_args()
base=args.base.rstrip('/')
out=Path('site')
out.mkdir(exist_ok=True)
papers=json.loads(Path('papers.json').read_text())
esc=html.escape
css=Path('style.css').read_text()
def page(title,body,meta='',back='./'):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Abhishek Roushan</title>{meta}
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Crimson+Pro:wght@400&amp;family=Spline+Sans+Mono:wght@400&amp;display=swap">
<style>{css}</style></head>
<body><header><a class="brand" href="{back}" aria-label="Abhishek Roushan home">
<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.15" aria-hidden="true">
<ellipse cx="12" cy="12" rx="4" ry="11"/><ellipse cx="12" cy="12" rx="4" ry="11" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="4" ry="11" transform="rotate(120 12 12)"/><circle cx="12" cy="12" r="1" fill="currentColor"/></svg>abhishek roushan</a>
<nav aria-label="contact"><a href="mailto:aroushan@purdue.edu">email</a><a href="https://github.com/aroushanIO">github</a><a href="https://scholar.google.com/citations?user=K_P31JYAAAAJ&amp;hl=en">scholar</a></nav></header>
<nav class="side" aria-label="main"><a class="work" href="{back if back!='./' else ''}#scorecard">work</a><a class="recent" href="{back if back!='./' else ''}#lately">lately</a></nav>
<main>{body}</main></body></html>"""
labels={'sdss':'auditing the sky','workflows':'reusable agent workflows','language':'private languages','escrow':'escrow judges'}
papers.sort(key=lambda p:p['date'],reverse=True)
rows=[]
urls=[base+'/']
for p in papers:
    slug=p['slug']
    folder=out/slug
    folder.mkdir(exist_ok=True)
    dest=folder/'paper.pdf'
    title=esc(p['title'])
    doi=p['doi']
    date=datetime.date.fromisoformat(p['date']).strftime('%d %b %Y')
    url=base+'/'+slug+'/'
    urls.append(url)
    tags=dict(title=p['title'],author='Roushan, Abhishek',publication_date=p['date'].replace('-','/'),doi=doi,abstract_html_url=url)
    pdf=p['pdf']
    if not args.preview:
        subprocess.run(['curl','--fail','--location','--retry','4','--max-time','120','--silent','--show-error',pdf,'-o',str(dest)],check=True)
        data=dest.read_bytes()
        if not data.startswith(b'%PDF-') or hashlib.md5(data,usedforsecurity=False).hexdigest()!=p['md5']:
            raise ValueError('Unverified file for '+slug)
        tags['pdf_url']=url+'paper.pdf'
        pdf='paper.pdf'
    meta=''.join(f'<meta name="citation_{k}" content="{esc(v)}">\n' for k,v in tags.items())
    if not args.preview:
        meta+=f'<link rel="canonical" href="{url}">'
    bib='@misc{roushan2026'+slug+',\n  author = {Roushan, Abhishek},\n  title = {{'+p['title']+'}},\n  year = {2026},\n  howpublished = {Zenodo preprint},\n  doi = {'+doi+'},\n  url = {https://doi.org/'+doi+'}\n}'
    (folder/'cite.bib').write_text(bib+'\n')
    abstract=''.join('<p class="abstract">'+esc(x)+'</p>' for x in p['abstract'].split('\n\n'))
    content=f"""<div class="paper"><small>{p['topic']} · Preprint · {date}</small>
<h1>{title}</h1><p>Abhishek Roushan</p>
<nav><a class="btn" href="{pdf}">Read PDF ↗</a><a href="https://doi.org/{doi}">{doi}</a><a href="cite.bib" download>Download BibTeX</a></nav>
<h2>Abstract</h2>{abstract}
<details><summary>Cite this paper</summary><pre>{esc(bib)}</pre></details>
<a href="../">← all papers</a></div><footer>preprint · <a href="https://creativecommons.org/licenses/by/4.0/">cc by 4.0</a></footer>"""
    (folder/'index.html').write_text(page(p['title'],content,meta,'../'))
    path=pdf if args.preview else slug+'/'+pdf
    number=len(papers)-len(rows)
    rows.append(f"""<details name="projects">
<summary><span class="number">{number:02}</span><span>{esc(labels.get(slug,p['title']))}</span><time datetime="{p['date']}">{date.lower()}</time></summary>
<div class="info"><small>{esc(p['topic'].lower())} · preprint</small>
<h2><a href="{slug}/">{title}</a></h2><p>{esc(p['summary'])}</p>
<nav aria-label="{title}"><a href="{slug}/">abstract ↗</a><a href="{path}">pdf ↗</a><a href="{slug}/cite.bib" download>bibtex ↓</a></nav></div></details>""")
intro="""<div class="index">
<section id="lately"><small>december 2026 · west lafayette</small>
<h1>what makes a label trustworthy?</h1>
<p>In my <a href="sdss/">latest preprint</a>, I compared classifications from three sky surveys. The catalogs disagreed on 82 objects. For each one, I want to know whether the label is wrong or the surveys saw different evidence.</p>
<p>Next I want to test that with a blind review of spectra, mixing disagreements with cases where the surveys agree.</p><a href="#scorecard">← all work</a></section>
<section id="scorecard" aria-label="research by Abhishek Roushan">
<details name="projects"><summary><span class="number">??</span><span>what’s next?</span><span></span></summary>
<div class="info"><p>I’m looking for astronomers interested in reviewing spectra where SDSS, DESI and LAMOST disagree.</p><nav><a href="#lately">research notes →</a><a href="mailto:aroushan@purdue.edu">get in touch ↗</a></nav></div></details>"""
(out/'index.html').write_text(page('Research',intro+''.join(rows)+'</section></div>'))
if not args.preview:
    (out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+esc(u)+'</loc></url>' for u in urls)+'</urlset>')
