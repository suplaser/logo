"""Assemble independent SVGs and derive the website measurements from the same paths."""
from pathlib import Path
from copy import deepcopy
import json
import re
import math
import xml.etree.ElementTree as ET

from fontTools.svgLib.path import parse_path
from fontTools.pens.boundsPen import BoundsPen
from pathdata import place, expand

SOURCE = Path('source')


def read(name):
    raw = (SOURCE / (name + '.json')).read_text(encoding='utf-8')
    if name != 'inks' and '"$' in raw:
        tokens = read('inks')
        raw = re.sub(r'"\$(\w+)"', lambda m: json.dumps(tokens[m[1]]), raw)
    return json.loads(raw)


def write(file, data):
    Path(file).parent.mkdir(parents=True, exist_ok=True)
    Path(file).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def layer(name):
    root = ET.parse(SOURCE / (name + '.svg')).getroot()
    for e in root.iter():
        e.tag = e.tag.split('}')[-1]
    return root[0]


def bounds(nodes):
    pen = BoundsPen(None)
    for p in nodes:
        parse_path(p.get('d'), pen)
    x, y, right, bottom = pen.bounds
    return dict(zip(('x','y','width','height'), [round(n, 3) for n in (x,y,right-x,bottom-y)]))


def measure(nodes, labels):
    rows = []
    for node, text in zip(nodes, labels, strict=True):
        row = dict(text=text, id=node.get('id'), **bounds(node.iter('path')))
        if rows:
            prev = rows[-1]
            prev['gapAfter'] = round(row['x']-prev['x']-prev['width'],3)
        rows.append(row)
    return rows


def lettering(layout, dx, dy):
    for name in ('chinese', 'pinyin'):
        origin = layout.get(name+'Origin')
        origins = layout.get(name+'Origins')
        if not origin and not origins:
            continue
        group = layer(name)
        for i, p in enumerate(group.iter('path')):
            x, y, scale = map(float, re.fullmatch(
                r'translate\(([^ ]+) ([^)]+)\) scale\(([^)]+)\)', p.attrib.pop('transform')).groups())
            if not i:
                left, top = x, y
            if origins:
                x, y = origins[i]
            else:
                x, y = x-left+origin[0], y-top+origin[1]
            p.set('d', place(p.get('d'), x+dx, y+dy, scale))
        yield group


def geometry(group):
    """Measure the circular arcs in the master rather than the cubic approximation."""
    ring = expand(group.find('path').get('d'))
    sectors = [expand(p.get('d')) for p in group.find('g')]
    x, y = map(float, sectors[0][0][-2:])
    outer, inner = float(ring[1][1]), float(ring[3][1])
    radius = float(sectors[0][2][1])
    return (x, y), outer, inner, radius


def symbol(layout, cx, cy):
    group = layer('symbol')
    (x,y), outer, _, _ = geometry(group)
    k = layout['outerRadius']/outer
    for p in group.iter('path'):
        p.set('d', place(p.get('d'), cx-x*k, cy-y*k, k, 6, False))
    if layout['name'] == '小尺寸图标':
        tips = layer('small')
        path = tips.find('path')
        coords = expand(path.get('d'))
        tx,ty = map(float,coords[0][-2:])
        r = float(coords[2][1])
        scale = geometry(group)[3]/r
        if (tx,ty,r) != (cx,cy,geometry(group)[3]):
            path.set('d',place(path.get('d'),cx-tx*scale,cy-ty*scale,scale,6,False))
        group.remove(group.find('g'))
        group.append(tips)
    return group


def palette_for(layout, color, offset=(0,0), letters=None):
    """Project gradient handles from master coordinates into the target layout."""
    result = deepcopy(color)
    (ox,oy),outer,_,ray = geometry(layer('symbol'))
    scale = layout['outerRadius']/outer
    cx,cy = [n+d for n,d in zip(layout['center'],offset)]
    for name,g in result['gradients'].items():
        if g['type']=='radialGradient':
            g.update(cx=cx,cy=cy,r=ray*scale)
        elif name=='letters':
            if letters is not None:
                box=bounds(letters.iter('path'))
                g.update(x1=box['x'],y1=box['y'],x2=box['x'],y2=round(box['y']+box['height'],6))
        else:
            for prop in ('x1','x2','y1','y2'):
                center,origin=(cx,ox) if prop[0]=='x' else (cy,oy)
                g[prop]=round(center+(g[prop]-origin)*scale,6)
    return result


def fmt(n):
    return str(round(n,6)).removesuffix('.0')


def paint(svg, palette, prefix):
    defs = ET.Element('defs')
    for key in ('ring','rays','chinese','pinyin'):
        item = svg.find(".//*[@id='%s']" % key)
        if item is None:
            continue
        color = palette[key]
        if color.startswith('url'):
            ref = color[5:-1]
            spec = palette['gradients'][ref]
            name = prefix+'-'+ref
            color = 'url(#'+name+')'
            g = ET.SubElement(defs, spec['type'], id=name, gradientUnits='userSpaceOnUse')
            for prop, n in spec.items():
                if prop in ('type','stops'):
                    continue
                g.set(prop, fmt(n))
            for stop in spec['stops']:
                ET.SubElement(g,'stop',{'offset':fmt(stop['offset']), 'stop-color':stop['color']})
        item.set('fill',color)
    if len(defs):
        svg.insert(1,defs)


def assemble(i, layout, key, palette, file, prefix, corner=0):
    red = key == 'red-bg'
    canvas = layout['redBackground'] if red else layout
    w,h = map(fmt,canvas['canvas'])
    dx,dy = canvas.get('offset',(0,0))
    cx,cy = layout['center']
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=w,height=h,viewBox=f'0 0 {w} {h}')
    ET.SubElement(svg,'title').text = '超强伟业 · '+layout['name']+' · '+palette['name']
    if palette['background'] != 'transparent':
        rect = ET.SubElement(svg,'rect',width=w,height=h,fill=palette['background'])
        if corner:
            rect.set('rx',fmt(corner))
    svg.append(symbol(layout,cx+dx,cy+dy))
    svg.extend(lettering(layout,dx,dy))
    palette=palette_for(layout,palette,(dx,dy),svg.find("./g[@id='chinese']"))
    paint(svg,palette,prefix)
    save(svg,file,prefix)
    return svg


def save(root,file,prefix):
    svg = deepcopy(root)
    for node in svg.iter():
        if 'id' in node.attrib and not node.tag.endswith('Gradient'):
            node.set('id',prefix+'-'+node.get('id'))
    ET.indent(svg)
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(ET.tostring(svg,encoding='unicode')+'\n',encoding='utf-8')


def drawing(layouts, art, palettes):
    details = []
    for i,(layout,svg) in enumerate(zip(layouts,art,strict=True)):
        d = {k:v for k,v in layout.items() if k in ('name','source','canvas','center','outerRadius','redBackground')}
        _,outer,inner,ray = geometry(layer('symbol'))
        d.update(innerRadius=d['outerRadius']*inner/outer, rayRadius=d['outerRadius']*ray/outer)
        if i<5:
            red = d['redBackground']
            red['center'] = [a+b for a,b in zip(d['center'],red['offset'])]
        if i<4:
            group=svg.find("./g[@id='chinese']")
            d['chinese']=bounds(group)
            d['characters']=[dict(text=t,**bounds([p])) for t,p in zip('超强伟业',group,strict=True)]
        if i<2:
            d['pinyin']=bounds(svg.find("./g[@id='pinyin']").iter('path'))
        details.append(d)
    svg=art[0]
    base={k:v for k,v in details[0].items() if k not in ('name','redBackground','characters')}
    cn=svg.find("./g[@id='chinese']")
    py=svg.find("./g[@id='pinyin']")
    c, p=base['chinese'],base['pinyin']
    cx,cy=base['center']
    def angle(op):
        a,b=map(float,op[-2:])
        return round(math.degrees(math.atan2(b-cy,a-cx)) % 360,3)

    right=cx+base['outerRadius']
    base.update(symbolWidth=2*base['outerRadius'],symbolToTextGap=c['x']-right,
                lineGap=round(p['y']-c['y']-c['height'],3))
    path=svg.find(".//*[@id='ring']").get('d')
    start,arc,*_=expand(path)
    lo,hi=angle(arc),angle(start)
    base['ring']=dict(thickness=base['outerRadius']-base['innerRadius'],gapStartDeg=lo,
                      gapEndDeg=hi,retainedDeg=360-(hi-lo),path=path)
    rays=[]
    for ray in svg.find(".//*[@id='rays']"):
        path=ray.get('d')
        ops=expand(path)
        a,b=angle(ops[1]),angle(ops[2])
        rays.append(dict(id=ray.get('id'),axisDeg=(a+b)/2,startDeg=a,endDeg=b,
                         arcStart=list(map(float,ops[1][-2:])),arcEnd=list(map(float,ops[2][-2:])),path=path))
    base['rays']=dict(count=len(rays),sectorWidthDeg=rays[0]['endDeg']-rays[0]['startDeg'],
                      stepDeg=rays[1]['axisDeg']-rays[0]['axisDeg'],
                      edgeClearanceDeg=rays[0]['startDeg']-lo,items=rays)
    base['characters']=measure(cn,'超强伟业')
    base['words']=measure(py,['CHAO','QIANG','WEI','YE'])
    base['letters']=measure(py.iter('path'),'CHAOQIANGWEIYE')
    write('drawing/parameters.json',dict(units='SVG user units',
          coordinates='左上角为原点，X 向右，Y 向下。角度从 X 轴正向顺时针计算。',
          reference='标准横版 · 标准蓝橙',standard=base,layouts=details,standardLayoutPalettes=palettes))


def extras(art, colors, exports):
    """Independent wordmarks and flattened paths, with holes preserved by winding."""
    jobs = [(n,a,list(a.iter('path'))) for n,a in zip(
        ['logo','stack','short','column','mark'],art[:5],strict=True)]
    for name,caption,groups in [('chinese','中文',['chinese']),('pinyin','拼音',['pinyin']),
                                ('wordmark','双行文字',['chinese','pinyin'])]:
        paths=[p for g in groups for p in art[0].find("./g[@id='%s']"%g).iter('path')]
        box=bounds(paths)
        w,h=fmt(box['width']),fmt(box['height'])
        svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=w,height=h,viewBox=f'0 0 {w} {h}')
        ET.SubElement(svg,'title').text='超强伟业 · '+caption
        for p in paths:
            ET.SubElement(svg,'path',d=place(p.get('d'),-box['x'],-box['y']))
        for key in ['blue','white','black']:
            svg.set('fill',colors[key]['chinese'])
            label=colors[key]['name'] if key!='blue' else '标准蓝'
            file=Path('assets/07-独立文字')/f'超强伟业-{caption}-{label}.svg'
            save(svg,file,'')
            exports[name+('' if key=='blue' else '-'+key)+'.svg']=str(file)
        jobs.append((name,svg,list(svg.iter('path'))))
    for name,original,paths in jobs:
        svg=ET.Element('svg',**original.attrib)
        svg.attrib.pop('fill',None)
        for p in paths:
            ET.SubElement(svg,'path',d=p.get('d'))
        label=original.find('title').text.split(' · ')[1]
        file=Path('assets/08-加工轮廓')/f'超强伟业-{label}-轮廓.svg'
        save(svg,file,'')
        exports[name+'-cad.svg']=str(file)


def generate():
    layouts,colors,icons,exports=map(read,('layouts','colors','icons','exports'))
    art=[]
    palettes=[]
    images=[]
    for key,c in colors.items():
        parent=c.pop('inherit',key)
        c['gradients']=colors[parent].get('gradients',{})
        for i,l in enumerate(layouts[:5]):
            file=Path(l['source'].replace('标准蓝橙',c['name']))
            svg=assemble(i,l,key,c,file,f'cq-{i+1}-{key}')
            if key=='blue':
                art.append(svg)
            if i==0:
                offset=l['redBackground']['offset'] if key=='red-bg' else (0,0)
                palette=palette_for(l,dict(c,source=str(file)),offset,svg.find("./g[@id='chinese']"))
                palettes.append(palette)
            png=file.parent.parent/'PNG'/file.with_suffix('.png').name
            images.append([str(file),str(png),l['pngWidth'][key=='red-bg']])
    for idx,icon in enumerate(icons,1):
        key=icon['palette']
        folder=Path('assets/06-头像与网站')/icon['directory']
        for i in range(5,9):
            l=layouts[i]
            file=folder/(icon['avatar'] if i==5 else Path(l['source']).name)
            c=dict(colors[key],background=icon['background'],name=icon['directory'][3:])
            if i!=5:
                c.update(icon.get('web',{}))
            if i==7:
                c.update(icon.get('small',{}))
            svg=assemble(i,l,key,c,file,f'cq-icon-{idx}-{i}',icon['cornerRadius'] if i!=5 else 0)
            if idx==2:
                art.append(svg)
    drawing(layouts,art,palettes)
    extras(art,colors,exports)
    return art,images,icons,exports
