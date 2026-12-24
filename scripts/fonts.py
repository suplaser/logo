"""Build simple outlines and their color layers. The TTX holds no brand outlines."""
from pathlib import Path
import base64
import re
import json
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from vectors import layer, read, bounds


def font_layouts(params, font, style):
    """Compute CSS box metrics and TTF advances from the same layout bounds."""
    em = font['head'].unitsPerEm
    result = {}
    for i, name in enumerate(['logo','stack','short','column','mark','wordmark']):
        layout = params['layouts'][i if i<5 else 0]
        width,height = layout['canvas']
        x,y = 0,0
        if name=='wordmark':
            cn,py = layout['chinese'],layout['pinyin']
            x,y = min(cn['x'],py['x']),cn['y']
            width = max(t['x']+t['width'] for t in [cn,py])-x
            height = py['y']+py['height']-y
        advance = round(width*em/height)
        fields = dict(advance=advance,ratio=advance/em,scale=em/height,x=x,y=y,split='100%')
        if 'pinyin' in layout:
            py_top=layout['pinyin']['y']
            cn_end=layout['chinese']['y']+layout['chinese']['height']
            cut=py_top-min(style['splitClearance'],(py_top-cn_end)/2)
            fields['split']=f'{100*(cut-y)/height:.6f}%'
        if name!='wordmark':
            cx,cy=layout['center']
            fields['at']=(100*cx/width,100*cy/height)
            fields['radius']=round(layout['rayRadius']/height,8)
        result[name]=fields
    return result


def combinations(layouts, font):
    cmap={name:code for code,name in font.getBestCmap().items()}
    rules=[]
    for name in ('mark','logo','short','stack','column','wordmark'):
        m=layouts[name]
        def code(suffix):
            n=cmap.get(name+suffix)
            return f'"\\{n:x}"' if n is not None else 'none'
        lines=[f'.cqwy-{name} {{',f"  --cqwy-w: {m['ratio']}em;",
               f"  --cqwy-all: {code('')};",f"  --cqwy-base: {code('.ink')};",
               f"  --cqwy-glow: {code('.beam')};"]
        if 'at' in m:
            x,y=m['at']
            pos=f'{x:g}% {y:g}%' if name=='mark' else f'{x:.6f}% {y:.6f}%'
            lines.extend([f'  --cqwy-at: {pos};', f"  --cqwy-r: {m['radius']}em;"])
        lines.extend([f"  --cqwy-split: {m['split']};",'}'])
        rules.append('\n'.join(lines))
    return '\n'.join(rules)


def generate(art):
    f=TTFont(recalcTimestamp=False)
    f.importXML('source/font.ttx')
    f['loca']=newTable('loca')
    style=read('font')
    params=read_parameters()
    layouts=font_layouts(params,f,style)
    ascent=f['hhea'].ascent
    cap=f['OS/2'].sCapHeight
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
        metrics=layouts[name]
        scale=metrics['scale']
        x,y=-metrics['x']*scale,ascent+metrics['y']*scale
        for variant in mx:
            if variant.split('.')[0]==name:
                mx[variant]=(metrics['advance'],mx[variant][1])
        if name!='wordmark':
            main.insert(0,svg.find(".//*[@id='ring']"))
            draw(name+'.beam',svg.find(".//*[@id='rays']"),scale,x,y)
        draw(name+'.main',main,scale,x,y)
        if py:
            draw(name+'.py',py,scale,x,y)

    names=[f.getBestCmap()[ord(c)] for c in '超强伟业CHAOQIANGWEIYE']
    masters=[*layer('chinese'),*layer('pinyin').iter('path')]
    standard=params['standard']
    metrics=standard['characters']+standard['letters']
    advances={}
    for i,name in enumerate(names):
        if name in advances:
            continue
        ratio=cap/metrics[0 if i<4 else 5]['height']
        ref=masters[0 if i<4 else 5]
        sc=cap/bounds([ref])['height']
        def baseline(node):
            return float(node.get('transform').split(')')[0].split()[1])
        correction=(baseline(ref)-baseline(masters[i]))/float(ref.get('transform').split('scale(')[1][:-1])
        draw(name,[masters[i]],sc,0,cap+correction*sc)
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
    for row,values in zip(f['CPAL'].palettes,style['palettes'],strict=True):
        row[:]=[Color.fromHex(code) for code in values]
    folder=Path('webfont')
    for ext in ['ttf','woff','woff2']:
        f.flavor=None if ext=='ttf' else ext
        f.save(folder/('cqwy-brand.'+ext))

    css=Path('source/font.css').read_text()
    tokens={k:v.lower() for k,v in read('inks').items()}
    tokens['white']='#fff' if tokens['white']=='#ffffff' else tokens['white']
    tokens.update(combinations=combinations(layouts,f),
                  descent=str(f['hhea'].descent/f['head'].unitsPerEm),
                  haloAngle=str(style['linearAngles']['halo']),
                  raysAngle=str(style['linearAngles']['gold-rays']))
    for token,value in tokens.items():
        css=css.replace('{{'+token+'}}',value)
    for name,gradient in [('blue','gold-orange'),('red','gold-rays'),('gold','halo'),('gold','gold-rays')]:
        stops=colors[name]['gradients'][gradient]['stops']
        value=', '.join('%s %g%%'%(s['color'],100*s['offset']) for s in stops)
        css=css.replace('{{'+name+'-'+gradient+'}}',value)
    assert '{{' not in css
    (folder/'cqwy.css').write_text(css)
    inline=base64.b64encode((folder/'cqwy-brand.woff2').read_bytes()).decode()
    embedded=re.sub(r'src: url\(.*?;', 'src: url("data:font/woff2;base64,'+inline+'") format("woff2");',css,count=1,flags=re.S)
    (folder/'cqwy-inline.css').write_text(embedded)
    page=Path('source/font-demo.html').read_text()
    cmap={name:code for code,name in f.getBestCmap().items()}
    rows=[[k,label,layouts[k]['ratio'],size,cmap[k+'.color'],cmap[k]] for k,label,size in style['samples']]
    page=page.replace('{{shapes}}',json.dumps(rows,ensure_ascii=False)).replace(
        '{{swatches}}',json.dumps(style['swatches'],ensure_ascii=False)).replace('{{blue}}',tokens['blue'])
    (folder/'index.html').write_text(page)
    (folder/'cqwy-preview.html').write_text(re.sub('<link rel="stylesheet" href="cqwy.css[^"]*">',lambda _: '<style>\n'+embedded+'</style>',page))
    return {name:m['ratio'] for name,m in layouts.items()}


def read_parameters():
    return json.loads(Path('drawing/parameters.json').read_text())
