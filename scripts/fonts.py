"""Build simple outlines and their color layers. The TTX holds no brand outlines."""
from pathlib import Path
import base64
import re
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from vectors import layer, read, bounds


def generate(art):
    f=TTFont(recalcTimestamp=False)
    f.importXML('source/font.ttx')
    f['loca']=newTable('loca')
    glyf=f['glyf']
    mx=f['hmtx'].metrics

    def draw(name, nodes, scale, x, y):
        pen=TTGlyphPen(None)
        target=TransformPen(Cu2QuPen(pen,0.35),(scale,0,0,-scale,x,y))
        for node in nodes:
            parse_path(node.get('d'),target)
        g=pen.glyph()
        g.recalcBounds(glyf)
        glyf[name]=g
        mx[name]=(mx[name][0],g.xMin)

    for i,name in enumerate(['logo','stack','short','column','mark','wordmark']):
        svg=art[i if i<5 else 0]
        main=list(svg.findall("./g[@id='chinese']/path"))
        py=list(svg.findall("./g[@id='pinyin']/g/path"))
        if name=='wordmark':
            v=bounds(main+py)
            scale=2048/v['height']
            x,y=-v['x']*scale,1776+v['y']*scale
        else:
            scale=2048/float(svg.get('height'))
            x,y=0,1776
            main.insert(0,svg.find(".//*[@id='ring']"))
            draw(name+'.beam',svg.find(".//*[@id='rays']"),scale,x,y)
        draw(name+'.main',main,scale,x,y)
        if py:
            draw(name+'.py',py,scale,x,y)

    names=[f.getBestCmap()[ord(c)] for c in '超强伟业CHAOQIANGWEIYE']
    masters=[*layer('chinese'),*layer('pinyin').iter('path')]
    standard=read_parameters()
    metrics=standard['characters']+standard['letters']
    advances={}
    for i,name in enumerate(names):
        if name in advances:
            continue
        ratio=1504/metrics[0 if i<4 else 5]['height']
        ref=masters[0 if i<4 else 5]
        sc=1504/bounds([ref])['height']
        draw(name,[masters[i]],sc,0,1504+(0.69*sc if i in (4,7,8,12) else 0))
        advance=round((metrics[i+1]['x']-metrics[i]['x'])*ratio) if i not in (3,7,12,14) else glyf[name].xMax
        advances[name]=advance
        mx[name]=(advance,0)
    mx['space']=(round(standard['words'][0]['gapAfter']*ratio),0)
    pairs=[]
    for i in [10,14,15]:
        name=names[i]
        advance=round((metrics[i+1]['x']-metrics[i]['x'])*ratio) if i!=15 else glyf[name].xMax
        pairs.append('pos %s %s %d;'%(name,'space' if i==15 else names[i+1],advance-advances[name]))
    addOpenTypeFeaturesFromString(f,'feature kern { '+' '.join(pairs)+' } kern;')
    f['OS/2'].usWinDescent=max(f['OS/2'].usWinDescent,-glyf['Q'].yMin)
    f['OS/2'].recalcAvgCharWidth(f)
    colors=read('colors')
    from fontTools.ttLib.tables.C_P_A_L_ import Color
    for idx,code in enumerate([colors['flat'][k] for k in ('ring','rays','pinyin')]):
        f['CPAL'].palettes[0][idx]=Color.fromHex(code)
    folder=Path('webfont')
    for ext in ['ttf','woff','woff2']:
        f.flavor=None if ext=='ttf' else ext
        f.save(folder/('cqwy-brand.'+ext))

    css=Path('source/font.css').read_text()
    for token,value in {'#144b90':colors['blue']['ring'],'#ed7916':colors['flat']['rays'],
                        '#d70c18':colors['red']['ring'],'#a2690c':colors['red']['pinyin']}.items():
        css=css.replace(token,value.lower())
    for name,gradient in [('blue','gold-orange'),('red','gold-rays'),('gold','halo'),('gold','gold-rays')]:
        stops=colors[name]['gradients'][gradient]['stops']
        value=', '.join('%s %g%%'%(s['color'],100*s['offset']) for s in stops)
        css=css.replace('{{'+name+'-'+gradient+'}}',value)
    assert '{{' not in css
    (folder/'cqwy.css').write_text(css)
    inline=base64.b64encode((folder/'cqwy-brand.woff2').read_bytes()).decode()
    embedded=re.sub(r'src: url\(.*?;', 'src: url("data:font/woff2;base64,'+inline+'") format("woff2");',css,count=1,flags=re.S)
    (folder/'cqwy-inline.css').write_text(embedded)
    page=(folder/'index.html').read_text()
    (folder/'cqwy-preview.html').write_text(re.sub('<link rel="stylesheet" href="cqwy.css[^"]*">',lambda _: '<style>\n'+embedded+'</style>',page))


def read_parameters():
    import json
    return json.loads(Path('drawing/parameters.json').read_text())['standard']
