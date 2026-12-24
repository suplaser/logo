"""Change the masters in isolation to catch stale measurements and hard-coded colors."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import shutil
import subprocess
import sys

from fontTools.ttLib import TTFont

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'scripts'))
import fonts
import guide
import vectors


def verify():
    shutil.copytree(root/'source', 'source')
    Path('webfont').mkdir()
    inks = vectors.read('inks')
    inks.update(blue='#125678', red='#9A1234')
    vectors.write('source/inks.json', inks)
    layouts = vectors.read('layouts')
    base = layouts[0]
    base['canvas'][0] += 30
    base['pinyinOrigin'][1] += 8
    base['center'][0] += 1
    vectors.write('source/layouts.json', layouts)
    art, _, icons, _ = vectors.generate()
    guide.generate()
    ratios = fonts.generate(art)
    w,h = base['canvas']
    data = fonts.read_parameters()
    page = Path('index.html').read_text()
    assert f'标准横版宽 {w}' in page and '--blue:#125678' in page
    assert '拼音上沿为 Y = '+vectors.fmt(base['pinyinOrigin'][1]) in page
    gradient = data['standardLayoutPalettes'][0]['gradients']['gold-orange']
    assert gradient['cx']==base['center'][0]
    assert icons[2]['background']==inks['blue']
    assert inks['blue'] in Path(base['source']).read_text()
    with TTFont('webfont/cqwy-brand.woff2') as font:
        em = font['head'].unitsPerEm
        assert font['hmtx']['logo'][0]==round(w*em/h)
        assert ratios['logo']==round(w*em/h)/em
        assert font['CPAL'].palettes[0][0].hex()[:7].upper()==inks['blue']
    css = Path('webfont/cqwy.css').read_text()
    assert f"--cqwy-w: {ratios['logo']}em" in css and '#125678' in css
    sheets = vectors.read('previews')
    subprocess.run(['node',str(root/'scripts/render.cjs')],check=True,
                   input=json.dumps(dict(images=[],icons=[],previews=sheets)).encode())
    subprocess.run(['node','-e',"""
const sharp = require('sharp');
(async () => {
  for (const [file, color] of JSON.parse(process.argv[1])) {
    const data = await sharp(file).removeAlpha().raw().toBuffer();
    let count=0;
    for (let i=0;i<data.length;i+=3) if (data.readUIntBE(i,3)===parseInt(color.slice(1),16)) count++;
    require('node:assert')(count>10000, file);
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
""",json.dumps([[sheets[i]['file'],inks[key]] for i,key in enumerate(['blue','red'])])],
        env=dict(os.environ, NODE_PATH=os.pathsep.join(filter(None,[str(root/'node_modules'),os.getenv('NODE_PATH')]))),
        check=True)
    print('Verified alternate colors, geometry, dimensions, fonts and preview backgrounds.')


if __name__=='__main__':
    with TemporaryDirectory() as location:
        os.chdir(location)
        try:
            verify()
        finally:
            os.chdir(root)
