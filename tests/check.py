"""Offline validation of brand outputs. Use explicit snapshots for intentional outline edits."""
import base64
import hashlib
import json
import re
import struct
import sys
from pathlib import Path
import os
import zipfile
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit, unquote
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0,str(Path('scripts').resolve()))
from pathdata import expand
from vectors import bounds

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_vectors():
    geometry={}
    gradients=set()
    count=0
    metrics=json.loads(Path('drawing/parameters.json').read_text())
    for file in sorted(Path('assets').rglob('*.svg')):
        svg=ET.parse(file).getroot()
        ids=[node.get('id') for node in svg.iter() if node.get('id')]
        assert len(set(ids))==len(ids),file
        for node in svg.iter():
            assert node.tag.split('}')[-1] not in ('text','image','use','script','foreignObject')
            if node.tag.endswith('Gradient'):
                assert node.get('id') not in gradients,file
                gradients.add(node.get('id'))
            if 'url(' in node.get('fill',''):
                assert node.get('fill')[5:-1] in ids,file
        paths=[p for p in svg.iter() if p.get('d')]
        w,h=float(svg.get('width')),float(svg.get('height'))
        for p in paths:
            d=p.get('d')
            assert d.endswith('Z') and d.count('M')==d.count('Z'),file
            assert 'transform' not in p.attrib
            # BoundsPen approximates large circular arcs by cubics. Check the analytic outer radius.
            if d.startswith("M") and re.match(r"^M[0-9.]+ [0-9.]+A[0-9.]+ [0-9.]+ 0 1 1",d):
                start,arc,*_ = expand(d)
                cx,low,r = map(float,(start[1],start[2],arc[1]))
                assert cx>=r and cx+r<=w and low>=2*r and low<=h
                continue
            b=bounds([p])
            for x,length,limit in [('x','width',w),('y','height',h)]:
                assert b[x]>=-0.001 and b[x]+b[length]<=limit+0.001,(file,b)
        if '08-加工轮廓' in str(file):
            assert all(p.tag.endswith('path') and set(p.attrib)=={'d'} for p in svg)
        if file.parts[1][:2] in ('01','02','03','04'):
            i=int(file.parts[1][:2])-1
            l=metrics['layouts'][i]
            dx,dy=l['redBackground']['offset'] if '红底金标' in file.name else (0,0)
            glyphs=[p for p in paths if 'glyph-' in p.get('id','')]
            assert len(glyphs)==(18 if i<2 else 4)
            count+=len(glyphs)
            for p,t in zip(glyphs,l['characters']):
                v=bounds([p])
                assert abs(v['x']-t['x']-dx)<0.001 and abs(v['y']-t['y']-dy)<0.001
            for p in glyphs:
                key=(i, '红底金标' in file.name,p.get('id').split('glyph-')[1])
                ops=expand(p.get('d'))
                assert geometry.setdefault(key,ops)==ops,file
    assert count==396
    baseline=json.loads(Path('tests/outlines.json').read_text())
    for name,expected in baseline.items():
        root=ET.parse(name)
        data='\n'.join(p.get('d') for p in root.iter() if 'glyph-' in p.get('id',''))
        assert hashlib.sha256(data.encode()).hexdigest()==expected, name
    print('Checked',count,'glyphs and',len(gradients),'unique gradients')


def check_fonts():
    results=[]
    for ext in ['ttf','woff','woff2']:
        f=TTFont('webfont/cqwy-brand.'+ext)
        outlines={}
        gs=f.getGlyphSet()
        for name in f.getGlyphOrder():
            p=RecordingPen()
            gs[name].draw(p)
            if name!='space':
                assert p.value,name
            outlines[name]=p.value
        results.append((outlines,f.getBestCmap(),f['hmtx'].metrics))
    assert results[0]==results[1]==results[2]
    css=Path('webfont/cqwy.css').read_text()
    urls=re.findall(r'url\("(.+?)"\) format\("(.+?)"\)',css)
    assert len(urls)==3
    for (url,fmt),ext in zip(urls,['woff2','woff','ttf']):
        p=Path('webfont')/urlsplit(url).path
        assert fmt==('truetype' if ext=='ttf' else ext)
        assert p.suffix=='.'+ext and urlsplit(url).query=='h='+sha(p)[:10],url
    data=base64.b64encode(Path('webfont/cqwy-brand.woff2').read_bytes())
    for path in ['webfont/cqwy-inline.css','webfont/cqwy-preview.html','skills/suplaser-logo/assets/cqwy-inline.css']:
        assert data in Path(path).read_bytes()
    print('Font outlines, format URLs and embedded WOFF2 verified')


def check_files():
    catalog=json.JSONDecoder().raw_decode(Path('catalog.js').read_text().split(' = ',1)[1])[0]
    for path,(size,w,h,rev) in catalog.items():
        p=Path(path)
        assert p.stat().st_size==size and sha(p)[:10]==rev,path
    bundle=Path('skills/suplaser-logo/assets')
    for name,(path,digest) in json.loads((bundle/'catalog.json').read_text()).items():
        assert sha(path)==digest and path in catalog
        if (bundle/name).exists():
            assert sha(bundle/name)==digest,name
    for folder,name in [('assets','超强伟业-标志套装'),('webfont','cqwy-webfont')]:
        with zipfile.ZipFile('downloads/'+name+'.zip') as z:
            expected={p for p in catalog if p.startswith(folder+'/') and p!='webfont/cqwy-preview.html'}
            for entry in z.namelist():
                path=folder+'/'+entry.split('/',1)[1]
                assert z.read(entry)==Path(path).read_bytes()
                expected.remove(path)
            assert not expected,expected
    for p in [Path('index.html'),*Path('assets').rglob('*.html'),Path('webfont/index.html')]:
        for url in re.findall(r'(?:href|src)="([^"]+)"',p.read_text()):
            parts=urlsplit(url)
            if not parts.scheme and parts.path:
                file=p.parent/unquote(parts.path)
                assert file.is_file(),file
                if parts.query.startswith('h='):
                    assert parts.query[2:]==sha(file)[:10],url
    for p in Path('assets').rglob('*.ico'):
        data=p.read_bytes()
        assert struct.unpack_from('<HHH',data)==(0,1,6)
        for i,n in enumerate([16,32,48,64,128,256]):
            size,pos=struct.unpack_from('<II',data,14+16*i)
            assert data[pos:pos+size]==p.with_name('favicon-'+str(n)+'.png').read_bytes()
    print('Verified',len(catalog),'catalog entries, archives, local links and icon sizes')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run tests without -O')
    check_vectors()
    check_fonts()
    check_files()
