"""Assemble independent SVGs and derive the website measurements from the same paths."""
from pathlib import Path
from copy import deepcopy
import json
import re
import xml.etree.ElementTree as ET

from fontTools.svgLib.path import parse_path
from fontTools.pens.boundsPen import BoundsPen
from pathdata import place, expand

SOURCE = Path('source')


def read(name):
    return json.loads((SOURCE / (name + '.json')).read_text(encoding='utf-8'))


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


def symbol(layout, cx, cy):
    group = layer('symbol')
    k = layout['outerRadius']/256
    for p in group.iter('path'):
        p.set('d', place(p.get('d'), cx-256*k, cy-256*k, k, 6, False))
    if layout['name'] == '小尺寸图标':
        group.remove(group.find('g'))
        group.append(layer('small'))
    return group


def fmt(n):
    return str(round(n,6)).removesuffix('.0')


def paint(svg, palette, cx, cy, radius, prefix):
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
                if ref == 'letters':
                    v = bounds(item.iter('path'))
                    val = v['x'] if prop.startswith('x') else v['y']+(v['height'] if prop=='y2' else 0)
                else:
                    val = n*radius/256 if prop=='r' else (cx if 'x' in prop else cy)+(n-256)*radius/256
                g.set(prop, fmt(val))
            for stop in spec['stops']:
                ET.SubElement(g,'stop',{'offset':fmt(stop['offset']), 'stop-color':stop['color']})
        item.set('fill',color)
    if len(defs):
        svg.insert(1,defs)


def assemble(i, layout, key, palette, file, prefix, digital=False):
    red = key == 'red-bg'
    canvas = layout['redBackground'] if red else layout
    w,h = map(fmt,canvas['canvas'])
    dx,dy = canvas.get('offset',(0,0))
    cx,cy = layout['center']
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=w,height=h,viewBox=f'0 0 {w} {h}')
    ET.SubElement(svg,'title').text = '超强伟业 · '+layout['name']+' · '+palette['name']
    if palette['background'] != 'transparent':
        rect = ET.SubElement(svg,'rect',width=w,height=h,fill=palette['background'])
        if digital and i!=5 and key in ('inverse','gold'):
            rect.set('rx','224')
    svg.append(symbol(layout,cx+dx,cy+dy))
    svg.extend(lettering(layout,dx,dy))
    paint(svg,palette,cx+dx,cy+dy,layout['outerRadius'],prefix)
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
        d.update(innerRadius=d['outerRadius']/2, rayRadius=d['outerRadius']*1.125)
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
    base.update(symbolWidth=2*base['outerRadius'],symbolToTextGap=c['x']-2*base['outerRadius'],
                lineGap=p['y']-c['y']-c['height'])
    base['ring']=dict(thickness=128,gapStartDeg=30,gapEndDeg=90,retainedDeg=300,
                      path=svg.find(".//*[@id='ring']").get('d'))
    rays=[]
    for ray in svg.find(".//*[@id='rays']"):
        axis=int(ray.get('id').split('-')[-1])
        path=ray.get('d')
        ops=expand(path)
        rays.append(dict(id=ray.get('id'),axisDeg=axis,startDeg=axis-2.5,endDeg=axis+2.5,
                         arcStart=list(map(float,ops[1][-2:])),arcEnd=list(map(float,ops[2][-2:])),path=path))
    base['rays']=dict(count=len(rays),sectorWidthDeg=5,stepDeg=10,edgeClearanceDeg=2.5,items=rays)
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
                palette=dict(c,source=str(file))
                if key=='red-bg':
                    palette=deepcopy(palette)
                    for g in svg.find('defs'):
                        ref=g.get('id').removeprefix('cq-1-red-bg-')
                        for k,v in g.attrib.items():
                            if k in ('x1','x2','y1','y2'):
                                palette['gradients'][ref][k]=float(v)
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
            if key=='inverse' and i!=5:
                c['rays']='#FFA52F'
            if i==7 and key=='red':
                c['rays']='#CD8D12'
            if i==7 and key=='gold':
                c.update(ring='#FFDE84',rays='#FFF0AF')
            svg=assemble(i,l,key,c,file,f'cq-icon-{idx}-{i}',True)
            if idx==2:
                art.append(svg)
    drawing(layouts,art,palettes)
    extras(art,colors,exports)
    return art,images,icons,exports
