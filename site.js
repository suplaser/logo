'use strict';
const $ = id => document.getElementById(id);
const icons = {
  github:'<path fill="currentColor" stroke="none" d="M12 .6a11.7 11.7 0 0 0-3.7 22.8c.6.1.8-.2.8-.6v-2.2c-3.3.7-4-1.4-4-1.4-.5-1.3-1.3-1.7-1.3-1.7-1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1.1 1.8 2.8 1.3 3.5 1 .1-.8.4-1.3.7-1.6-2.6-.3-5.4-1.3-5.4-5.8 0-1.3.5-2.4 1.2-3.2-.1-.3-.5-1.5.2-3.1 0 0 1-.3 3.2 1.2a11.1 11.1 0 0 1 5.9 0c2.2-1.5 3.2-1.2 3.2-1.2.7 1.6.3 2.8.1 3.1.8.8 1.3 1.9 1.3 3.2 0 4.5-2.8 5.5-5.4 5.8.4.4.8 1.1.8 2.2v3.2c0 .4.2.7.8.6A11.7 11.7 0 0 0 12 .6Z"/>',
  box:'<path d="M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5m-9 5v10M7.5 4.5l9 5V14"/>',
  book:'<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>',
  expand:'<path d="M4 9V4h5m6 0h5v5m0 6v5h-5M9 20H4v-5"/>',
  close:'<path d="M6 6l12 12M6 18 18 6"/>',
  grid:'<rect x="3" y="3" width="18" height="18" rx="3"/><path stroke="none" fill="currentColor" d="M4 4h8v8H4zm8 8h8v8h-8z"/>',
  white:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
  dark:'<path d="M20.7 13.1A9 9 0 0 1 10.9 3.3a9 9 0 1 0 9.8 9.8Z"/>',
  soft:'<rect x="3" y="3" width="18" height="18" rx="4" fill="#d0dbeb"/>',
  plus:'<path d="M5 12h14M12 5v14"/>',minus:'<path d="M5 12h14"/>',
  size:'<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M6 5v4m4-4v2m4-2v4m4-4v2"/>',
  dl:'<path d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4"/>',
  copy:'<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 5q0-2-2-2H5Q3 3 3 5v8q0 2 2 2"/>',
  check:'<path stroke-width="2.6" d="m5 12 4 4L19 6"/>',
  type:'<path d="M4 7V4h16v3M12 4v16M8 20h8"/>'
};
const icon=(id,size=18)=>'<svg aria-hidden="true" width="'+size+'" height="'+size+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">'+icons[id]+'</svg>';
document.querySelectorAll('[data-i]').forEach(el=>el.insertAdjacentHTML('afterbegin',icon(el.dataset.i)));
const pages={logos:'品牌标志',icons:'头像与图标',fonts:'网页字体',drawing:'LOGO 绘制方法',skill:'Skill 用法'};
const types=[
 ['标准横版','logo','适用于网站页眉、产品手册和演示文稿。'],
 ['上下组合','stack','适用于居中排版的封面、展板和方形包装。'],
 ['中文横版','short','省去拼音，适合设备铭牌和紧凑的横向空间。'],
 ['中文竖排','column','汉字自上而下排列，适合设备侧面和竖牌。'],
 ['独立图标','mark','适用于工具栏、界面角标和小尺寸品牌标记。'],
 ['双行文字','wordmark','保留中文与拼音的相对位置和字距。']
];
const palettes=Object.values(brandColors).map((theme,i)=>[
 theme.name,theme.ring,theme.rays,
 ['grid','grid','grid','grid','dark','dark','white','red','grid'][i],
 ['','flat','mono','mono','mono','inverse','red','gold','gold'][i]
]);
const digital=[
 ['标准蓝橙 · 白底','标准蓝橙-白底','头像-标准蓝橙-白底','#fff','#144b90','soft'],
 ['标准蓝橙 · 透明底','标准蓝橙-透明底','头像-标准蓝橙-透明底','transparent','#144b90','grid'],
 ['蓝底白橙','蓝底白橙','蓝底头像','#144b90','#ffa52f','soft'],
 ['节日红金 · 白底','节日红金-白底','红金头像-白底','#fff','#d70c18','soft'],
 ['节日红金 · 透明底','节日红金-透明底','红金头像-透明底','transparent','#d70c18','grid'],
 ['红底金标','节日红金-红底','红底金标头像','#d70c18','#ffd875','soft']
];
const iconTypes=[
 ['社交头像','avatar','圆环与画布同心。圆形仅用于预览，下载文件为正方形。'],
 ['浏览器图标','browser','ICO 包含 16、32、48、64、128 和 256 px 六种尺寸。'],
 ['网页应用图标','app','提供主屏幕图标和网页应用常用的两种尺寸。']
];
const iconFiles=[
 [['PNG · 1024','avatar.png'],['SVG','avatar.svg']],
 [['ICO','favicon.ico'],['SVG','favicon.svg'],['小尺寸 SVG','favicon-small.svg'],...[16,32,48,64,128,256].map(n=>['PNG · '+n,'favicon-'+n+'.png'])],
 [['PNG · 180','apple-touch-icon.png'],['PNG · 192','favicon-192.png'],['PNG · 512','favicon-512.png'],['SVG','web-app.svg']]
];
function assetUrl(path) {
 if(location.protocol==='file:')return path;
 return path+'?h='+catalog[path][3];
}
const packageFiles=['downloads/超强伟业-标志套装.zip','downloads/cqwy-webfont.zip'];
const states={
 logos:{type:0,color:0,format:0,bg:'grid'},
 icons:{type:0,color:0,format:0,bg:'soft',round:true},
 fonts:{type:0,color:0,bg:'grid',size:108,preferredSize:108}
};
let page='logos', state=states.logos, zoom=1, dx=0, dy=0, drag=null, timer;
const canvas=$('stage'),display=$('display'),cfg=$('config'),below=$('below');
function logoFile(i=state.type,c=state.color,ext='svg'){
 const n=types[i][0];
 return 'assets/0'+(i+1)+'-'+n+'/'+ext.toUpperCase()+'/超强伟业-'+n+'-'+palettes[c][0]+'.'+ext;
}
function iconFile(file,c=state.color){
 const row=digital[c];
 return 'assets/06-头像与网站/0'+(c+1)+'-'+row[1]+'/'+file.replace('avatar.', '超强伟业-'+row[2]+'.');
}
function selected(){
 if(page==='logos')return logoFile(state.type,state.color,state.format?'png':'svg');
 if(page==='icons')return iconFile(iconFiles[state.type][state.format][1]);
 return packageFiles[1];
}
const basename=p=>p.split('/').pop();
const bytes=p=>{const n=catalog[p][0];return n>=1048576?(n/1048576).toFixed(2)+' MB':(n/1024).toFixed(1)+' KB'};
const fontClass=(i=state.type)=>'cqwy-'+types[i][1]+(palettes[state.color][4]?' cqwy-'+palettes[state.color][4]:'');
function fontStyle(size){
 const c=state.color;
 return 'font-size:'+size+'px'+([2,3,4].includes(c)?';color:'+palettes[c][1]:'');
}
function notice(text){
 clearTimeout(timer);$('feedback').textContent=text;$('feedback').classList.add('show');
 timer=setTimeout(()=>$('feedback').classList.remove('show'),2400);
}
function dialog(title,body){
 $('modalTitle').textContent=title;$('inside').innerHTML=body;if(!$('popup').open)$('popup').showModal();
}
function copyText(str,message='代码已复制'){
 const fallback=()=>{dialog('选中并复制','<textarea class="copy-fallback" readonly aria-label="代码"></textarea>');const box=$('inside').querySelector('textarea');box.value=str;box.select()};
 if(!navigator.clipboard)return fallback();
 navigator.clipboard.writeText(str).then(()=>notice(message),fallback);
}
async function copyAsset(){
 const p=selected();
 if(location.protocol==='file:'){notice('请在 HTTP 网站中使用复制功能，或直接下载文件');return}
 try{
  const res=await fetch(assetUrl(p));if(!res.ok)throw Error();
  if(p.endsWith('.svg')){
   const xml=await res.text();
   const prefix='cq-'+crypto.getRandomValues(new Uint32Array(1))[0].toString(16)+'-';
   return copyText(xml.replace(/(id="|url\(#)([a-zA-Z][\w.-]*)/g,(_,lead,id)=>lead+prefix+id));
  }
  if(!navigator.clipboard||!window.ClipboardItem)throw Error();
  await navigator.clipboard.write([new ClipboardItem({'image/png':await res.blob()})]);notice('图片已复制');
 }catch{notice('当前环境无法复制，请使用下载按钮')}
}
function backgrounds(){
 const buttons=[['grid','点阵背景'],['white','白色背景'],['dark','深色背景'],['red','红色背景']];
 if(page==='icons')buttons.push(['soft','浅灰背景']);
 $('bg').innerHTML=buttons.map(([v,label])=>'<button type="button" data-background="'+v+'" title="'+label+'" aria-label="'+label+'" aria-pressed="'+(state.bg===v)+'">'+(v==='red'?'<span class="bgred"></span>':icon(v,17))+'</button>').join('');
 canvas.dataset.bg=state.bg;
}
function setZoom(n){
 zoom=Math.max(.5,Math.min(4,n));
 if(zoom<=1)dx=dy=0;
 display.style.transform='translate('+dx+'px,'+dy+'px) scale('+zoom+')';
 $('viewport').classList.toggle('drag',zoom>1);$('reset').textContent=Math.round(zoom*100)+'%';
 $('minus').disabled=zoom<=.5;$('plus').disabled=zoom>=4;
}
function reset(){dx=dy=0;setZoom(1)}
function fit(){
 const w=canvas.clientWidth,h=canvas.clientHeight;
 if(!w||!h)return;
 if(page==='fonts'){
  const ratios=[3.53,1,4.99,.238,1,3.414];
  const max=Math.max(20,Math.floor(Math.min(h-135,(w-55)/ratios[state.type],320)));
  state.size=Math.min(max,state.preferredSize);$('font-size').max=max;$('font-size').value=state.size;
  $('size-val').textContent=state.size+' px';
  display.style.width='auto';display.style.height='auto';display.firstElementChild.style.cssText=fontStyle(state.size);
  const background=state.bg==='dark'?'#101f35':state.bg==='red'?'#d70c18':'';
  const attr=fontStyle(state.size)+(background?';background:'+background:'');
  $('snippet').textContent='<link rel="stylesheet" href="./webfont/cqwy-inline.css">\n<span class="'+fontClass()+'" role="img" aria-label="超强伟业" style="'+attr+'"></span>';
  return;
 }
 const p=display.querySelector('img').getAttribute('src').split('?')[0];
 const [,x,y]=catalog[p],ratio=x/y;
 const wide=ratio>2;
 const mxW=w*(wide?(w<530?.87:.72):.69);
 const mxH=h-(h<330?124:148);
 const height=Math.min(mxW/ratio,mxH);
 display.style.width=height*ratio+'px';display.style.height=height+'px';
}
function showPreview(){
 const file=selected();
 let label='';
 if(page==='fonts'){
  display.innerHTML='<span class="fontart '+fontClass()+'" role="img" aria-label="超强伟业"></span>';
  label='.'+fontClass().split(' ')[0];
 }else{
  const p=file.endsWith('.ico')?iconFile('favicon-256.png'):file;
  const alt=(page==='icons'?iconTypes:types)[state.type][0]+'预览';
  display.innerHTML='<img alt="'+alt+'" draggable="false" class="'+(page==='icons'&&state.type===0&&state.round?'round':'')+'" src="'+assetUrl(p)+'">';
  const [,x,y]=catalog[file];
  label=file.endsWith('.ico')?'16 – 256 px':x+' × '+y+(file.endsWith('.svg')?'':' px');
 }
 $('measure').innerHTML=icon(page==='fonts'?'type':'size',16)+label;
 backgrounds();reset();fit();
}
function paint(c,idx){
 if(page==='icons'){
  const [label,,,a,b]=c;
  return a==='transparent'?'linear-gradient(135deg,transparent 48%,'+b+' 49%),repeating-conic-gradient(#ccd5df 0% 25%,white 0% 50%) 0 0 / 10px 10px':
   'linear-gradient(135deg,'+a+' 54%,'+b+' 54%)';
 }
 const theme=Object.values(brandColors)[idx];
 const solid=theme.background==='transparent'?theme.ring:theme.background;
 const main=solid.startsWith('#')?solid:theme.gradients.halo.stops[0].color;
 if(theme.rays===main)return main;
 const gs=brandColors[theme.inherit]||theme;
 const stops=gs.gradients?.[theme.rays.slice(5,-1)]?.stops;
 const tail=stops?stops.map(v=>v.color+' '+(50+v.offset*50)+'%').join(','):theme.rays+' 50%';
 return 'linear-gradient(135deg,'+main+' 50%,'+tail+')';
}
function swatchPicker(){
 const items=page==='icons'?digital:palettes;
 let html='<div><div class="label">配色<span class="palette-name">'+items[state.color][0]+(page==='icons'?'':'<button class="mini-action" id="colors-copy">复制色值</button>')+'</span></div><div class="swatches">';
 items.forEach((c,i)=>{
  if(page==='fonts'&&i===8)return;
  const title=page==='fonts'&&i===7?'金色':c[0];
  html+='<button class="swatch" data-color="'+i+'" title="'+title+'" aria-label="'+title+'" aria-pressed="'+(state.color===i)+'" style="--sw:'+paint(c,i)+'"></button>';
 });
 return html+'</div></div>';
}
function options(label,list,value,key='format'){
 return '<div><div class="label">'+label+'</div><div class="'+(list.length>3?'fields':'opts')+'">'+list.map((v,i)=>'<button class="chip" data-'+key+'="'+i+'" aria-pressed="'+(i===value)+'">'+v+'</button>').join('')+'</div></div>';
}
function controls(){
 const [title,,sub]=(page==='icons'?iconTypes:types)[state.type],p=selected();
 let html='<div class="block"><h2>'+title+'</h2><p class="sub">'+sub+'</p></div>'+swatchPicker();
 if(page==='fonts'){
  html+='<div><label class="label" for="font-size">字体大小<output id="size-val"></output></label><input id="font-size" class="range" type="range" min="16" max="320" value="'+state.size+'"></div>';
 }else if(page==='icons'){
  if(state.type===0)html+=options('预览裁切',['圆形','方形'],state.round?0:1,'crop');
  html+=options('文件格式',iconFiles[state.type].map(i=>i[0]),state.format);
 }else{
  html+=options('文件格式'+(state.format?'<button class="mini-action" id="png-size">自定义尺寸</button>':''),['SVG <em>矢量</em>','PNG <em>位图</em>'],state.format);
 }
 const ext=p.split('.').pop().toUpperCase();
 const copyLabel=ext==='SVG'?'复制 SVG 代码':'复制 PNG 图片';
 const copyBtn=ext==='SVG'||ext==='PNG'?'<button class="copy" id="copy-asset" title="'+copyLabel+'" aria-label="'+copyLabel+'">'+icon('copy',19)+'</button>':'';
 html+='<div class="actions"><div class="link-row"><a class="primary" href="'+assetUrl(p)+'" download="'+basename(p)+'">'+icon('dl',19)+(page==='fonts'?'下载字体包':'下载 '+ext)+'</a>'+copyBtn+'</div>';
 let detail=page==='fonts'?'WOFF2 · WOFF · TTF · CSS':ext==='ICO'?'多尺寸图标':page==='icons'?(state.color===1||state.color===4?'透明背景':'自带底色'):(state.color===8?'自带红底':'透明背景')+(ext==='SVG'?' · 文字已转曲':'');
 html+='<div class="smallmeta">'+detail+' · '+bytes(p)+'</div></div>';
 cfg.innerHTML=html;
 if($('colors-copy'))$('colors-copy').onclick=showColors;
 if($('png-size'))$('png-size').onclick=customPng;
 if($('copy-asset'))$('copy-asset').onclick=copyAsset;
 if($('font-size'))$('font-size').oninput=e=>{state.preferredSize=+e.target.value;fit();remember()};
}
function choices(){
 const isIcon=page==='icons', isFont=page==='fonts';
 const items=isIcon?iconTypes:isFont?types:types.slice(0,5);
 const grid=items.map(([name,id],i)=>{
  const selected=i===state.type;
  let src,back='';
  if(isIcon){
   src=iconFile(['avatar.png','favicon.svg','favicon-192.png'][i]);
   back=state.color===0||state.color===3?'#eef2f7':'#fff';
  }else{
   back=state.color===7?'#d70c18':[4,5].includes(state.color)?'#102641':'#fff';
   if(i<5)src=logoFile(i,state.color);
  }
  const media=isFont?'<span class="'+fontClass(i)+'" style="'+fontStyle([37,76,26,82,69,35][i])+'"></span>':
    '<img src="'+assetUrl(src)+'" class="'+id+'" alt="">';
  return '<button class="tile" data-choice="'+i+'" aria-pressed="'+selected+'"><span class="tile-preview '+id+'" style="background:'+back+'">'+media+'</span><span class="tile-name">'+name+'</span><span class="tick">'+icon('check',15)+'</span></button>';
 }).join('');
 const code=isFont?'<div class="font-code"><pre id="snippet"></pre><button id="copy-code">'+icon('copy',17)+'复制代码</button></div>':'';
 let html=code+'<div class="font-title"><h2>'+(isIcon?'应用场景':isFont?'字形组合':'标志组合')+'</h2><span class="tiny">'+(state.type+1)+' / '+items.length+'</span></div><div class="grid">'+grid+'</div>';
 if(isIcon){
  html+='<div class="real-size"><h3>网站图标实际尺寸</h3>'+[16,32,48,64].map(n=>'<span><img width="'+n+'" height="'+n+'" alt="" src="'+assetUrl(iconFile('favicon-'+n+'.png'))+'">'+n+' px</span>').join('')+'</div>';
 }
 if(isFont){
  const fs=['cqwy-brand.woff2','cqwy-brand.woff','cqwy-brand.ttf','cqwy-inline.css','cqwy.css','cqwy-preview.html'];
  html+='<h2 style="margin-top:30px">字体与样式文件</h2><p class="info">单文件 CSS 已内嵌 WOFF2，可直接引用。外置 CSS 与字体文件请放在同一目录。</p><div class="files">'+fs.map(f=>'<a class="file-btn" href="'+assetUrl('webfont/'+f)+'" download="'+f+'">'+f+'<span>'+bytes('webfont/'+f)+'</span>'+icon('dl')+'</a>').join('')+'</div><h2>直接输入品牌文字</h2><p class="info">可输入以下品牌用字，其他文字由系统字体补齐。</p><div class="font-text"><span class="cqwy-text">超强伟业</span><span class="cqwy-text latin" lang="en">CHAO QIANG WEI YE</span></div>';
 }
 if(page==='logos')html+=exportSection();
 below.innerHTML=html;
 if($('copy-code'))$('copy-code').onclick=()=>copyText($('snippet').textContent);
}
$('year').textContent=Math.max(2026,new Date().getFullYear());
let lastPage='logos';
function showSkill(){
 const s=states[lastPage],font=lastPage==='fonts',digitalIcon=lastPage==='icons';
 const el=$('skill-preview');
 el.style.background=({dark:'#101f35',red:'#d70c18',white:'#fff',soft:'#e6ecf3'})[s.bg]||'#f0f4fa';
 const use=(digitalIcon?iconTypes:types)[s.type][0];
 const color=(digitalIcon?digital:palettes)[s.color][0];
 let request='';
 if(font){
  const brand=document.createElement('span');
  brand.className=fontClass();brand.setAttribute('aria-hidden','true');
  brand.style.cssText=fontStyle([48,88,35,90,86,46][s.type]);
  el.replaceChildren(brand);
  request='用 CQWY Brand 网页字体接入'+color+'的'+use+'标志，高度 '+s.size+'px。引用本地内嵌 CSS，添加无障碍名称。';
 }else{
  const image=document.createElement('img');
  const file=digitalIcon?iconFile(iconFiles[s.type][s.format][1]):logoFile(s.type,s.color,s.format?'png':'svg');
  image.alt=color+' · '+use;image.src=assetUrl(file);
  if(digitalIcon&&s.type===0&&s.round)image.className='round';
  el.replaceChildren(image);
  request=digitalIcon?'导出'+color+'的'+use+'（'+iconFiles[s.type][s.format][0]+'），保持圆环居中。':'在当前项目中使用'+color+'的'+use+'标志（'+(s.format?'PNG':'SVG')+'），按原比例显示。';
  if(digitalIcon&&s.type>0)request+='按项目的部署路径配置图标引用。';
 }
 $('request').textContent='$suplaser-logo '+request;
}
$('skill').addEventListener('click',event=>{
 const button=event.target.closest('[data-copy]');
 if(button)copyText($(button.dataset.copy).textContent,'已复制');
});

const preferenceKey='suplaser.logo.settings';
function remember(){
 try{localStorage.setItem(preferenceKey,JSON.stringify({...states,lastPage}));}catch{}
}
function restore(){
 try{
  const saved=JSON.parse(localStorage.getItem(preferenceKey)||'{}');
  if(Object.hasOwn(states,saved.lastPage))lastPage=saved.lastPage;
  for(const [key,s] of Object.entries(states)){
   const v=saved[key];
   if(!v)continue;
   const count=(n,max)=>Number.isInteger(n)&&n>=0&&n<max;
   if(count(v.type,{logos:5,icons:3,fonts:6}[key]))s.type=v.type;
   if(count(v.color,{logos:9,icons:6,fonts:8}[key]))s.color=v.color;
   if(['grid','dark','red','white','soft'].includes(v.bg))s.bg=v.bg;
   if(key==='icons'&&typeof v.round==='boolean')s.round=v.round;
   if(key==='fonts'){
    if(count(v.preferredSize,321)&&v.preferredSize>=16)s.size=s.preferredSize=v.preferredSize;
   }else if(count(v.format,key==='logos'?2:iconFiles[s.type].length))s.format=v.format;
  }
 }catch{}
}
function render(focus){
 document.body.dataset.page=page;
 $('heading').textContent=pages[page];
 document.title=pages[page]+' · 超强伟业品牌资源库';
 const tag=document.querySelector('.resource-name');
 tag.textContent=page==='skill'?'suplaser-logo':page==='fonts'?'CQWY Brand':'';
 tag.hidden=!tag.textContent;
 document.querySelectorAll('nav a').forEach(a=>{if(a.hash==='#'+page)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 const guide=page==='skill', drawing=page==='drawing';
 document.querySelector('.workspace').hidden=below.hidden=guide||drawing;
 $('drawing-panel').hidden=$('parameter-download').hidden=!drawing;
 $('help').hidden=drawing;
 $('skill').hidden=!guide;
 if(drawing){showDrawing();return}
 if(guide){showSkill();return}
 lastPage=page;remember();
 cfg.classList.toggle('font-config',page==='fonts');
 controls();choices();showPreview();
 if(focus)document.querySelector(focus)?.focus({preventScroll:true});
}
function route(){
 if(document.body.classList.contains('zoomed'))toggleExpand();
 const key=location.hash.slice(1);page=Object.hasOwn(pages,key)?key:'logos';state=states[page]||states[lastPage];
 render();window.scrollTo(0,0);
}
cfg.addEventListener('click',e=>{
 const b=e.target.closest('[data-format],[data-color],[data-crop]');
 if(!b)return;
 const [key]=Object.keys(b.dataset),v=+b.dataset[key];
 if(key==='crop')state.round=!v;
 else if(key==='color'){
  state.color=v;
  state.bg=page==='icons'?digital[v][5]:palettes[v][3];
 }else state.format=v;
 render('[data-'+key+'="'+v+'"]');
});
below.addEventListener('click',e=>{
 const b=e.target.closest('[data-choice]');if(!b)return;
 const next=+b.dataset.choice;
 if(page==='icons'){
  const file=iconFiles[state.type][state.format][1];
  state.format=Math.max(0,iconFiles[next].findIndex(row=>row[1]===file));
 }
 state.type=next;
 if(page==='fonts')state.preferredSize=[108,212,98,224,176,108][state.type];
 render('[data-choice="'+state.type+'"]');
 if(window.innerWidth<761)document.querySelector('.workspace').scrollIntoView({block:'start'});
});
$('bg').onclick=e=>{
 const b=e.target.closest('[data-background]');if(!b)return;
 state.bg=b.dataset.background;remember();backgrounds();if(page==='fonts')fit();
 document.querySelector('[data-background="'+state.bg+'"]').focus({preventScroll:true});
};
$('minus').onclick=()=>setZoom(zoom-.25);$('plus').onclick=()=>setZoom(zoom+.25);$('reset').onclick=reset;
const viewport=$('viewport');
viewport.onpointerdown=e=>{if(zoom<=1)return;drag=[e.clientX-dx,e.clientY-dy];viewport.setPointerCapture(e.pointerId)};
viewport.onpointermove=e=>{
 if(!drag)return;
 const limit=(value,n)=>Math.max(-n,Math.min(n,value));
 dx=limit(e.clientX-drag[0],display.clientWidth*zoom/2);dy=limit(e.clientY-drag[1],display.clientHeight*zoom/2);setZoom(zoom);
};
viewport.onlostpointercapture=()=>drag=null;
viewport.ondblclick=()=>{if(zoom===1)setZoom(2);else reset()};
function toggleExpand(){
 const on=document.body.classList.toggle('zoomed');
 const btn=$('expand');btn.innerHTML=icon(on?'close':'expand');btn.title=on?'退出大图':'放大预览';btn.setAttribute('aria-label',btn.title);
 for(const el of document.querySelectorAll('header,.titlebar,.settings,.below,footer'))el.inert=on;
 reset();fit();btn.focus({preventScroll:true});
}
$('expand').onclick=toggleExpand;
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('zoomed'))toggleExpand()});
$('dismiss').onclick=()=>$('popup').close();
$('popup').onclick=e=>{if(e.target===$('popup')){const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close()}};
$('packages').onclick=()=>dialog('下载资源包',packageFiles.map((p,i)=>'<a class="download-item" href="'+assetUrl(p)+'" download="'+basename(p)+'"><span class="glyph">'+icon(i?'type':'box',23)+'</span><span><strong>'+(i?'CQWY Brand 网页字体':'标志套装')+'</strong><small>'+(i?'字体、CSS 和示例页':'标志、头像和网站图标')+' · '+bytes(p)+'</small></span>'+icon('dl',21)+'</a>').join(''));
$('help').onclick=()=>dialog('使用指南','<div class="guide"><h3>选择合适的组合</h3><p>官网页眉使用标准横版，方形展板可选上下组合。窄长的设备侧面可使用中文竖排。</p><h3>配色与背景</h3><p>标准蓝橙使用蓝色 #144B90 和橙色渐变。预览背景不会写入下载文件。白橙、纯白和透明金标适合深色底图。</p><h3>文件格式</h3><p>SVG 适合缩放和编辑，PNG 适合直接插入文档。选择 PNG 后可以自定义尺寸。在标志组合下方可单独下载文字和加工轮廓。请按成品尺寸核对内孔和光束间隙。</p><h3>网页字体</h3><p>引用 cqwy-inline.css 即可显示组合标志。通过 font-size 设置高度，使用 cqwy-text 输入品牌文字。</p><h3>用 Skill 接入项目</h3><p>先选好样式，再打开顶部的「Skill 用法」。页面会自动生成对应指令，可直接复制给 Codex。</p></div>');
window.addEventListener('hashchange',route);window.addEventListener('resize',fit);
restore();
route();

function showColors(){
 const theme=Object.values(brandColors)[state.color];
 const gradients=(brandColors[theme.inherit]||theme).gradients;
 const list=new Map();
 for(const [key,label] of Object.entries({ring:'圆环',rays:'光束',chinese:'中文',pinyin:'拼音',background:'背景'})){
  const value=theme[key];
  if(!value||value==='transparent'||list.has(value))continue;
  list.set(value,label);
 }
 const row=(label,value)=>{
  const rgb='rgb('+value.slice(1).match(/../g).map(v=>parseInt(v,16)).join(', ')+')';
  return '<div class="ink-row"><i style="background:'+value+'"></i><span>'+label+'</span>'+
    [value,rgb].map(v=>'<button type="button" title="复制 '+v+'">'+v+'</button>').join('')+'</div>';
 };
 let html='<p class="info">点击 HEX 或 RGB 色值即可复制。以下为标准横版 SVG 的配色。</p>';
 for(const [value,label] of list){
  if(value.startsWith('#'))html+=row(label,value);
  else html+=gradients[value.slice(5,-1)].stops.map(t=>row(label+' '+Math.round(100*t.offset)+'%',t.color)).join('');
 }
 dialog(theme.name+' · 品牌色',html+'<p id="ink-result" role="status"></p>');
 $('inside').querySelectorAll('.ink-row button').forEach(btn=>{
  btn.onclick=async()=>{
   try{await navigator.clipboard.writeText(btn.textContent);$('ink-result').textContent='已复制 '+btn.textContent;}
   catch{copyText(btn.textContent);}
  };
 });
}

function exportSection(){
 const link=(key,label)=>{
  const path=extraFiles[key+'.svg'];
  return '<a download="'+basename(path)+'" href="'+assetUrl(path)+'">'+label+icon('dl',15)+'</a>';
 };
 const texts=[['chinese','中文'],['pinyin','拼音'],['wordmark','双行文字']];
 const cards=texts.map(([key,label])=>{
  const path=extraFiles[key+'.svg'];
  return '<article><div><img alt="'+label+'" src="'+assetUrl(path)+'"></div><h3>'+label+
    '</h3><div class="export-links">'+link(key,'标准蓝')+link(key+'-black','黑色')+link(key+'-white','白色')+'</div></article>';
 });
 const shapes=[...types.slice(0,5).map(([name,id])=>[id,name]),...texts];
 return '<section class="extras"><h2>独立文字 <small>SVG</small></h2><div class="text-cards">'+cards.join('')+
  '</div><h2>加工轮廓 <small>SVG</small></h2><p class="info">黑色闭合路径，无背景、描边和渐变。导入 CAD 或打标软件后，请按实物尺寸核对内孔、光束间隙和单位。</p>'+
  '<div class="export-links cad">'+shapes.map(([key,label])=>link(key+'-cad',label)).join('')+'</div></section>';
}

function customPng(){
 const vector=logoFile(state.type,state.color,'svg');
 const [,w,h]=catalog[vector];
 const [,pw,ph]=catalog[selected()];
 const field=(key,label,n)=>'<label>'+label+'（px）<input id="'+key+'" type="number" min="1" max="8192" step="1" required value="'+n+'"></label>';
 dialog('自定义 PNG 尺寸','<form id="png-form"><div class="dimensions">'+field('png-w','宽度',pw)+'<span>×</span>'+field('png-h','高度',ph)+
  '</div><p class="info">按原比例联动，最长边 8192 px，最多 1600 万像素。预览底色不会写入文件。</p>'+
  '<p role="status" id="png-message"></p><button type="submit" class="primary">生成并下载 PNG</button></form>');
 const form=$('png-form'),width=$('png-w'),height=$('png-h'),msg=$('png-message');
 function sync(from,to,ratio){
  msg.textContent='';
  to.value=from.valueAsNumber>0?Math.max(1,Math.round(from.valueAsNumber*ratio)):'';
 }
 width.oninput=()=>sync(width,height,h/w);
 height.oninput=()=>sync(height,width,w/h);
 form.onsubmit=async e=>{
  e.preventDefault();
  const x=width.valueAsNumber,y=height.valueAsNumber;
  if(x*y>16000000){msg.textContent='总像素过大，请减小尺寸。';return;}
  const submit=form.querySelector('button');
  submit.disabled=true;msg.textContent='正在生成…';
  try{
   const res=await fetch(assetUrl(vector));
   if(!res.ok)throw Error();
   const doc=new DOMParser().parseFromString(await res.text(),'image/svg+xml');
   doc.documentElement.setAttribute('width',x);
   doc.documentElement.setAttribute('height',y);
   const src=new Blob([new XMLSerializer().serializeToString(doc)],{type:'image/svg+xml'});
   const image=new Image();
   image.src=URL.createObjectURL(src);
   try{await image.decode();}finally{URL.revokeObjectURL(image.src);}
   const surface=document.createElement('canvas');
   surface.width=x;surface.height=y;
   surface.getContext('2d').drawImage(image,0,0,x,y);
   const png=await new Promise(resolve=>surface.toBlob(resolve,'image/png'));
   if(!png)throw Error();
   if(!$('popup').open||!form.isConnected)return;
   const a=document.createElement('a');
   a.href=URL.createObjectURL(png);
   a.download=basename(vector).replace('.svg','-'+x+'x'+y+'.png');
   a.click();
   setTimeout(()=>URL.revokeObjectURL(a.href),30000);
   msg.textContent='已生成 '+x+' × '+y+' px';
  }catch{msg.textContent='生成失败，请检查网络、减小尺寸或直接下载默认 PNG。';}
  finally{submit.disabled=false;}
 };
}
