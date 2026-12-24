'use strict';

// The downloadable measurements are also the data source for this page.
let drawingReady;
function showDrawing() {
  if (!drawingReady) {
    drawingReady = fetch($('parameter-download').getAttribute('href'))
      .then(response => {
        if (!response.ok) throw Error(response.status);
        return response.json();
      })
      .then(initDrawing)
      .catch(() => {
        drawingReady = null;
        const retry = document.createElement('button');
        retry.className = 'pack';
        retry.textContent = '参数未能加载，点击重试';
        retry.onclick = () => { retry.remove(); showDrawing(); };
        $('drawing-panel').prepend(retry);
      });
  }
  return drawingReady;
}

function initDrawing(data) {
  const base = data.standard;
  const colors = data.standardLayoutPalettes;
  const gradient = colors[0].gradients['gold-orange'];
  const numeric = value => Number(value.toFixed(2));
  const pair = pt => '(' + pt.map(numeric).join(', ') + ')';
  const dl = rows => rows.map(([key, value]) =>
    '<div><dt>' + key + '</dt><dd>' + value + '</dd></div>').join('');
  const table = (title, headings, rows) => {
    const th = headings.map(label => '<th scope="col">' + label + '</th>').join('');
    const body = rows.map(([key,...row]) => '<tr><th scope="row">' + key + '</th>' +
      row.map(value => '<td>' + value + '</td>').join('') + '</tr>').join('');
    return '<table aria-label="' + title + '"><thead><tr>' + th + '</tr></thead><tbody>' + body + '</tbody></table>';
  };
  const width = $('out-width'), unit = $('out-unit');
  const results = [
    ['画布高度', base.canvas[1]], ['圆环外径', base.symbolWidth],
    ['圆环内径', base.innerRadius * 2], ['光束半径', base.rayRadius],
    ['图文间距', base.symbolToTextGap], ['文字宽度', base.chinese.width],
    ['中文高度', base.chinese.height], ['两行间距', base.lineGap]
  ];
  function calculate() {
    const w = width.valueAsNumber, k = w / base.canvas[0];
    const valid = Number.isFinite(w) && k > 0;
    width.setAttribute('aria-invalid', String(!valid));
    const display = v => Number((k*v).toPrecision(6)) + ' ' + unit.value;
    $('scaled-result').innerHTML = valid
      ? dl(results.map(([name, n]) => [name, display(n)]))
      : '<p role="alert">请输入大于 0 的宽度。</p>';
  }
  width.addEventListener('input', calculate);
  unit.addEventListener('change', calculate);
  $('scale-reset').onclick = () => { width.value = base.canvas[0]; unit.value = 'px'; calculate(); };
  $('dimension-switch').onchange = e => {
    document.querySelector('.main-figure').classList.toggle('clean-draft', !e.target.checked);
  };
  calculate();

  // Use the exact arc endpoints stored in the SVG, including its rounding.
  $('ring-profile').setAttribute('d',base.ring.path);
  $('ring-path').textContent = base.ring.path;
  const rays = base.rays.items;
  $('beam-ink').innerHTML = gradient.stops.map(stop =>
    '<stop offset="' + stop.offset + '" stop-color="' + stop.color + '"/>').join('');
  $('beam-sectors').innerHTML = rays.map(ray => '<path d="' + ray.path + '"/>').join('');
  $('ray-labels').innerHTML = rays.map(ray => {
    const t = ray.axisDeg * Math.PI / 180;
    const x = 108 + 271 * Math.cos(t), y = 30 + 271 * Math.sin(t);
    return '<text x="' + x + '" y="' + y + '">' + ray.axisDeg + '°</text>';
  }).join('');
  const picker = $('beam-choices');
  picker.innerHTML = rays.map((ray,i) => '<button type="button" data-ray="' + i +
    '" aria-label="查看第 ' + (i+1) + ' 束，中心角度 ' + ray.axisDeg + '°">' + ray.axisDeg + '°</button>').join('');
  function pickRay(index) {
    const beam = rays[index];
    const t = beam.axisDeg * Math.PI / 180;
    const [cx,cy] = base.center;
    const r = base.rayRadius*1.06;
    $('beam-axis').setAttribute('d','M'+cx+' '+cy+'l'+(r*Math.cos(t))+' '+(r*Math.sin(t)));
    rays.forEach((_,i) => {
      picker.children[i].setAttribute('aria-pressed',String(i===index));
      $('beam-sectors').children[i].classList.toggle('secondary-beam', i!==index);
      $('ray-labels').children[i].classList.toggle('accent-ink',i===index);
    });
    $('beam-values').innerHTML = dl([
      ['第 '+(index+1)+' 束 · 起止角',beam.startDeg+'° – '+beam.endDeg+'°'],
      ['弧起点',pair(beam.arcStart)],['弧终点',pair(beam.arcEnd)]
    ]);
    $('ray-path').textContent = beam.path;
  }
  picker.onclick = e => {
    const b=e.target.closest('[data-ray]');
    if(b) pickRay(Number(b.dataset.ray));
  };
  pickRay(0);

  // Outline bounds, not advance widths or CSS line boxes.
  function measureText(rows, target, caption, lower) {
    const line = lower ? base.pinyin : base.chinese;
    const top = line.y, end = top + line.height;
    const bar = lower ? end + 28 : top - 29, label = lower ? bar + 36 : bar - 31;
    const guides = rows.map((g,i) => {
      const right = g.x + g.width, next = rows[i+1];
      const box = '<rect class="guideline" x="' + g.x + '" y="'+g.y+'" width="'+g.width+'" height="'+g.height+'"/>';
      if (!next) return box;
      return box + '<rect class="gap-fill" x="'+right+'" width="'+g.gapAfter+'" y="'+top+'" height="'+(end-top)+'"/>' +
        '<path class="dim" d="M'+right+' '+(lower?end:top)+'V'+bar+'H'+next.x+'V'+(lower?end:top)+'"/>' +
        '<text class="d-label" font-size="28" x="'+(right+g.gapAfter/2)+'" y="'+label+'">'+numeric(g.gapAfter)+'</text>';
    }).join('');
    $('glyph-boxes').insertAdjacentHTML('beforeend', guides);
    $(target).innerHTML=table(caption, ['轮廓','X','Y','宽','高'],rows.map(g =>
      [g.text, ...[g.x,g.y,g.width,g.height].map(numeric)]));
  }
  measureText(base.characters,'cn-dims','中文轮廓坐标',false);
  measureText(base.words,'py-dims','拼音词组坐标',true);
  $('letter-dims').innerHTML=table('拼音字母坐标和到下一字母的水平距离',
    ['字母','X','Y','宽','高','右侧间距'],base.letters.map((g,i) =>
      [String(i+1).padStart(2,'0')+' · '+g.text,...[g.x,g.y,g.width,g.height].map(numeric),
       g.gapAfter===undefined?'—':numeric(g.gapAfter)]));

  const hex = value => '<button type="button" data-hex="'+value+'" aria-label="复制色值 '+value+'"><i style="background:'+
    value+'"></i>'+value+'</button>';
  $('main-ink').innerHTML='<h3>圆环与文字</h3><div class="ink-bar" style="background:'+colors[0].ring+'"></div>'+hex(colors[0].ring);
  const stops = gradient.stops;
  const paint = stops.map(s=>s.color+' '+numeric(100*s.offset)+'%').join(',');
  $('radial-inks').innerHTML='<h3>光束 · 从圆心到外缘</h3><div class="ink-bar" style="background:linear-gradient(90deg,'+
    paint+')"></div><div class="ink-stops">'+stops.map(s=>'<div><span>'+numeric(s.offset*100)+'%</span>'+hex(s.color)+'</div>').join('')+'</div>';
  $('drawing-panel').addEventListener('click', e => {
    const b=e.target.closest('button[data-hex]');
    if(b)copyText(b.dataset.hex,'已复制 '+b.dataset.hex);
  });
  function describe(v,theme) {
    if(v==='transparent')return '透明';
    if(v.startsWith('#'))return hex(v);
    const grad = theme.gradients[v.slice(5,-1)];
    return '<div class="gradient-codes">'+grad.stops.map(s =>
      '<div>'+numeric(s.offset*100)+'% '+hex(s.color)+'</div>').join('')+'</div>';
  }
  $('ink-table').innerHTML=table('标准横版其他配色',['配色','圆环','光束','中文','拼音','背景'],
    colors.slice(1).map(theme => [theme.name,...['ring','rays','chinese','pinyin','background'].map(key =>describe(theme[key],theme))]));
  $('layout-table').innerHTML=table('蓝橙原色版式尺寸对照',['版式 · 下载 SVG','画布','圆心 (X, Y)','外半径','内半径','光束半径'],
    data.layouts.map(l=>['<a href="'+assetUrl(l.source)+'" download>'+l.name+icon('dl',15)+'</a>',l.canvas.join(' × '),pair(l.center),
      l.outerRadius,l.innerRadius,l.rayRadius]));
}
