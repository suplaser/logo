"""Render the dimension plates and descriptions from measured SVG coordinates."""
from pathlib import Path
from math import sin,cos,radians
import json
import re
from html import escape

from vectors import fmt, read


def rect(box):
    return '<rect class="guideline" '+ ' '.join(f'{k}="{fmt(v)}"' for k,v in box.items())+'/>'


def preview(base):
    w,h=base['canvas']
    return f'<image href="./{escape(base["source"])}" width="{w}" height="{h}"/>'


def overview(b):
    w,h=b['canvas']
    x,y=b['center']
    a=x+b['outerRadius']
    c=b['chinese']['x']
    ticks=[0,a,c,c+b['chinese']['width']]
    guides=''.join(f'M{t} 0V-82' for t in ticks)
    marks=''.join(f'M{t-9} {v+9}l18-18' for t,v in
                  [(t,-60) for t in ticks]+[(0,h+76),(w,h+76),(-85,0),(-85,h)])
    labels=''.join(f'<text x="{(left+right)/2}" y="-110" class="{style}">{fmt(right-left)}</text>'
                   for left,right,style in [(0,a,''),(a,c,'accent-ink'),(c,ticks[-1],'')])
    return f"""<svg class="drawing-figure main-figure" viewBox="-180 -164 {w+240} {h+328}" role="img"
        aria-label="标准横版宽 {w}，高 {h}。图形宽 {fmt(b['symbolWidth'])}，图文间距 {fmt(c-a)}，文字宽 {fmt(b['chinese']['width'])}。">
        <g class="draft-guides">
          <rect class="guideline" width="{w}" height="{h}"/>
          <path class="gap-fill" d="M{a} 0H{c}V{h}H{a}Z"/>
          {rect(b['chinese'])}
          {rect(b['pinyin'])}
        </g>
        {preview(b)}
        <g class="draft-guides">
          <path class="dim" d="{guides}M0-60H{ticks[-1]}M0 {h}v101M{w} {h}v101M0 {h+76}H{w}M0 0H-107M0 {h}H-107M-85 0V{h}"/>
          <path class="dim-tick" d="{marks}"/>
          <g class="d-label" font-size="41">
            {labels}<text x="{w/2}" y="{h+80}">{w}</text>
            <text transform="translate(-85 {h/2}) rotate(-90)">{h}</text>
          </g>
          <path class="center-mark" d="M{x-24} {y}h48M{x} {y-24}v48"/>
        </g>
      </svg>"""


def wordmark(b):
    cn,py=b['chinese'],b['pinyin']
    left=min(cn['x'],py['x'])
    right=max(row['x']+row['width'] for row in [cn,py])
    top,low=cn['y'],py['y']
    mid,end=top+cn['height'],low+py['height']
    gap=fmt(b['lineGap'])
    ticks=''.join(f'M{right} {v}h57' for v in [top,mid,low,end])
    view=f'{left} {top} {right-left} {end-top}'
    return f"""<p>图形右沿在 X = {fmt(b['center'][0]+b['outerRadius'])}，图文间距为 {fmt(b['symbolToTextGap'])}。中文起点 X = {fmt(cn['x'])}，拼音起点 X = {fmt(py['x'])}。复刻时沿用原始轮廓和字距。</p>
    <div class="draft word-board">
      <svg class="drawing-figure" viewBox="{left-100} {top-88} {right-left+273} {end-top+177}" role="img"
           aria-label="中文高度 {fmt(cn['height'])}，行间距 {gap}，拼音含字尾高度 {fmt(py['height'])}">
        <g id="glyph-boxes"></g>
        <svg x="{left}" y="{top}" width="{right-left}" height="{end-top}" viewBox="{view}" overflow="hidden">
          {preview(b)}
        </svg>
        <path class="dim" d="{ticks}M{right+30} {top}V{end}"/>
        <g class="d-label" font-size="27">
          <text x="{right+110}" y="{(top+mid)/2}">{fmt(cn['height'])}</text>
          <text x="{right+110}" y="{(mid+low)/2}" class="accent-ink">{gap}</text>
          <text x="{right+110}" y="{(low+end)/2}">{fmt(py['height'])}</text>
        </g>
      </svg>
    </div>"""


def gap_note(b):
    def describe(rows):
        gaps=[fmt(round(row['gapAfter'],2)) for row in rows[:-1]]
        return '均约为 '+gaps[0] if len(set(gaps))==1 else '依次约为 '+'、'.join(gaps)
    cn,py=b['chinese'],b['pinyin']
    return f"""<p class="drawing-note">X、Y 取各轮廓外接矩形的左上角。中文字距{describe(b['characters'])}，拼音词距{describe(b['words'])}。中文下沿为 Y = {fmt(cn['y']+cn['height'])}，拼音上沿为 Y = {fmt(py['y'])}。拼音下沿为 Y = {fmt(py['y']+py['height'])}。表中小数最多保留两位。</p>"""


def diagrams(data):
    b=data['standard']
    x,y=b['center']
    origin=f'{fmt(x)} {fmt(y)}'
    center=f'({fmt(x)}, {fmt(y)})'
    r,i,radius=b['outerRadius'],b['innerRadius'],b['rayRadius']
    ring=b['ring']
    lo,hi=ring['gapStartDeg'],ring['gapEndDeg']
    start,stop,opening=map(fmt,(lo,hi,hi-lo))
    outer,inner,ray=map(fmt,(r,i,radius))
    retained=fmt(ring['retainedDeg'])
    rays=b['rays']
    n=rays['count']
    first,last=(fmt(t['axisDeg']) for t in (rays['items'][0],rays['items'][-1]))

    def point(rad,deg):
        return f'{fmt(x+rad*cos(radians(deg)))} {fmt(y+rad*sin(radians(deg)))}'

    def arc(rad):
        return f'M{point(rad,lo)}A{rad} {rad} 0 0 1 {point(rad,hi)}'

    def dot(rad,deg):
        a,c=point(rad,deg).split()
        return f'<circle cx="{a}" cy="{c}" r="{r*0.02734}"/>'

    blue=data['standardLayoutPalettes'][0]['ring']
    card=f"""<p>以 {center} 为圆心画两个同心圆，去掉右下方 {start}° 至 {stop}° 的扇区。X 向右，Y 向下。从 X 轴正向起顺时针量角。</p>
      <div class="draft detail-board">
        <svg class="drawing-figure" viewBox="0 0 500 320" role="img" aria-label="外半径 {outer}，内半径 {inner}，保留 {retained} 度，开口 {opening} 度">
          <g transform="translate(232 152) scale({128/r}) translate({-x} {-y})">
            <path class="ring-ghost" d="M{origin}L{arc(r)[1:]}Z"/>
            <path id="ring-profile" fill="{blue}"/>
            <g class="guideline">
              <path d="M{point(1.16*r,180)}H{x+1.32*r}M{point(1.1*r,270)}V{y+1.2*r}"/>
              <path d="{arc(r)}{arc(i)}"/>
            </g>
            <path class="angle-line" d="M{point(1.16*r,hi)}L{origin}L{point(1.245*r,lo)}{arc(i+0.04*r)}"/>
            <path class="leader" d="M{origin}L{point(r,225)}H{x-1.27*r}M{origin}L{point(i,315)}H{x+1.28*r}"/>
            <g class="landmark">{dot(r,225)}{dot(i,315)}{dot(0,0)}</g>
          </g>
          <g class="d-label" font-size="15">
            <text x="70" y="45">R {outer}</text><text x="400" y="91">R {inner}</text>
            <text x="417" y="153">0°</text><text x="215" y="165">O</text>
            <g class="accent-ink"><text x="390" y="240">{start}°</text><text x="230" y="308">{stop}°</text><text x="279" y="234">{opening}°</text></g>
          </g>
        </svg>
      </div>
      <dl class="dimension-list">
        <div><dt>圆心 O</dt><dd>{center}</dd></div>
        <div><dt>外径 / 内径</dt><dd>{fmt(2*r)} / {fmt(2*i)}</dd></div>
        <div><dt>环厚</dt><dd>{outer} − {inner} = {fmt(r-i)}</dd></div>
        <div><dt>保留圆弧 / 开口</dt><dd>{retained}° / {opening}°</dd></div>
      </dl>"""
    beams=f"""<h2><span>02</span>排列光束</h2>
      <p>从同一圆心画半径 {ray}、张角 {fmt(rays['sectorWidthDeg'])}° 的扇形。第一束中线为 {first}°，依次旋转 {fmt(rays['stepDeg'])}°，共画 {n} 束。两侧各留 {fmt(rays['edgeClearanceDeg'])}°。</p>
      <div class="draft detail-board">
        <svg id="beam-figure" class="drawing-figure" viewBox="0 0 500 320" role="img" aria-label="{n} 束光线从 {first} 度到 {last} 度等角度排列">
          <defs><radialGradient id="beam-ink" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{radius}"></radialGradient></defs>
          <g transform="translate(108 30) scale({242/radius}) translate({-x} {-y})">
            <path class="guideline" d="M{origin}h{1.16*radius}{arc(radius)}{arc(r)}"/>
            <path class="dim" d="M{origin}L{point(1.1*radius,hi)}M{origin}L{point(1.11*radius,lo)}"/>
            <g id="beam-sectors" fill="url(#beam-ink)"></g>
            <path class="angle-line" id="beam-axis"/>
            <circle class="landmark" cx="{x}" cy="{y}" r="{radius/64}"/>
          </g>
          <g class="d-label" font-size="15"><text x="92" y="22">O</text><text x="408" y="31">0°</text><text x="374" y="158">{start}°</text><text x="79" y="296">{stop}°</text><g id="ray-labels"></g></g>
        </svg>
      </div>"""
    formula=f"""<details><summary>查看坐标公式和选中光束的 SVG 路径</summary><p>将起止角 θ 换算为弧度 t = θ × π / 180，依次计算两个端点。先从圆心连到起点，沿半径 {ray} 的圆弧画到终点，再闭合回圆心。</p><pre>x = {fmt(x)} + {ray} × cos(t)
y = {fmt(y)} + {ray} × sin(t)</pre>"""
    mark=data['layouts'][4]
    offset=mark['canvas'][1]/2-mark['center'][1]
    return dict(ring=card,beams=beams,formula=formula,
                colorNote=f'<p>光束共用一个径向渐变，中心为 {center}，半径为 {ray}。色标位置按离圆心的距离计算。点击色值即可复制。</p>',
                layoutNote=f'<p>下表采用标准蓝橙版的 SVG 坐标。独立图标的圆心相对画布中心向上偏移 {fmt(offset)} 个单位，为下方光束留出空间。</p>',
                smallNote='<p class="drawing-note">小尺寸图标使用专用的合并光束路径，便于缩小显示。红底金标版的额外留白和坐标偏移可查阅参数文件。</p>')


def generate():
    data=json.loads(Path('drawing/parameters.json').read_text())
    base=data['standard']
    inks=read('inks')
    values=dict(letterCount=len(base['letters']),blue=inks['blue'],red=inks['red'],overview=overview(base),wordmark=wordmark(base),gaps=gap_note(base),
                standard=base['source'],width=base['canvas'][0],**diagrams(data))
    source=Path('source/site.html').read_text()
    page=re.sub(r'{{(\w+)}}',lambda m:str(values[m[1]]),source)
    Path('index.html').write_text(page)
