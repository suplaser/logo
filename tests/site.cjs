// Exercise all public selection combinations without needing a running browser.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const vm = require('node:vm');
process.chdir(require('node:path').resolve(__dirname,'..'));
const script=fs.readFileSync('site.js','utf8');
const el = {addEventListener(){},classList:{},dataset:{}};
const api = {
  document:{getElementById:()=>el,querySelectorAll:()=>[],addEventListener(){}},
  location:{protocol:'https:'},window:{addEventListener(){}},
  localStorage:{setItem(key,value){this.value=value;},getItem(){return this.value;}},
  assert
};
for (const file of ['index.html','webfont/index.html','webfont/cqwy-preview.html']) {
  const page=fs.readFileSync(file,'utf8');
  assert.ok(!page.includes('{{'),file);
  for(const match of page.matchAll(/<script>([\s\S]*?)<\/script>/g))new vm.Script(match[1],{filename:file});
}
vm.runInNewContext(fs.readFileSync('catalog.js','utf8')+'\n'+script.replace('restore();\nroute();','')+`
for (const [,name] of types) assert.ok(fontRatios[name]>0, name);
assert.equal(digital.length,brandIcons.length);
assert.equal(brandInks.blue,brandColors.blue.ring);
for (page of ['logos','icons','fonts']) {
  state=states[page];
  for (state.type=0;state.type<({logos:5,icons:3,fonts:6})[page];state.type++) {
    for(state.color=0;state.color<({logos:9,icons:6,fonts:8})[page];state.color++) {
      const length=page==='icons'?iconFiles[state.type].length:page==='logos'?2:1;
      for(state.format=0;state.format<length;state.format++) {
        const file=selected();
        assert.ok(catalog[file],file);
        assert.ok(assetUrl(file).includes('?h='));
        assert.ok(!swatchPicker().includes('undefined'));
        if(page==='fonts'&&state.color===3)assert.ok(fontStyle(32).includes('#000000'));
      }
    }
  }
}
assert.equal(Object.keys(extraFiles).length,17);
assert.equal((exportSection().match(/<a download/g)||[]).length,17);
for (const p of Object.values(extraFiles))assert.ok(catalog[p],p);
page='logos';state=states.logos;
Object.assign(state,{type:1,format:1,color:4,bg:'dark'});
remember();
Object.assign(state,{type:0,format:0,color:0,bg:'grid'});
restore();
assert.equal(selected(),'assets/02-上下组合/PNG/超强伟业-上下组合-纯白.png');
`,api);
console.log('Site selections, colors, export links and saved settings verified');
