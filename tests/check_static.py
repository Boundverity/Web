"""Static checks that require only lxml, without network or a browser."""
from pathlib import Path
from urllib.parse import urlsplit
from lxml import html, etree
ROOT=Path(__file__).resolve().parents[1]
for path in ROOT.glob('*.html'):
    doc=html.parse(str(path))
    assert len(doc.xpath('//h1'))==1,path.name
    ids=doc.xpath('//*[@id]/@id')
    assert len(ids)==len(set(ids)),path.name
    assert doc.xpath('//a[@href="#main"]'),path.name
    for link in doc.xpath('//a/@href | //link[not(@rel="canonical")]/@href | //script[@src]/@src | //img/@src'):
        p=urlsplit(link)
        if p.scheme or p.netloc: continue
        target=ROOT/(p.path.lstrip('/') if p.path else path.name)
        if target.is_dir(): target=target/'index.html'
        assert target.exists(),(path.name,link)
        if p.fragment and target.suffix=='.html':
            assert html.parse(str(target)).xpath('//*[@id=$id]',id=p.fragment),(path.name,link)
    for label in doc.xpath('//label[@for]'):
        assert doc.xpath('//*[@id=$id]',id=label.get('for')),(path.name,label.get('for'))
    print('PASS',path.name)
tree=etree.parse(str(ROOT/'sitemap.xml'))
for url in tree.xpath('//*[local-name()="loc"]/text()'):
    p=urlsplit(url);target=ROOT/(p.path.lstrip('/') or 'index.html')
    assert target.exists(),url
    assert not html.parse(str(target)).xpath('//meta[@name="robots" and contains(@content,"noindex")]'),url
print('PASS sitemap')
