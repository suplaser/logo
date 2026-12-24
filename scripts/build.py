"""Rebuild the static site assets. Run from any directory with Python 3.11+."""
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
import fonts
import guide
import vectors

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = Path("skills/suplaser-logo/assets")


def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()


def refresh(page, pattern):
    def version(match):
        file = page.parent / match[1]
        return match[1] + "?h=" + digest(file)[:10]
    text = page.read_text(encoding="utf-8")
    page.write_text(re.sub(pattern + r"(?:\?h=[0-9a-f]+)*", version, text), encoding="utf-8")


def package(folder, name, files):
    output = Path("downloads") / (name + ".zip")
    output.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(output, "w") as archive:
        for file in sorted(files):
            entry = zipfile.ZipInfo(name + "/" + file.relative_to(folder).as_posix())
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, file.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return output


def metadata(p):
    width = height = None
    if p.suffix == '.png':
        width, height = struct.unpack('>II',p.read_bytes()[16:24])
    elif p.suffix == '.svg':
        root = ET.parse(p).getroot()
        width, height = (float(root.get(key)) for key in ('width','height'))
    elif p.suffix == '.ico':
        width = height = 256
    return [p.stat().st_size, width, height, digest(p)[:10]]


def main():
    os.chdir(ROOT)
    art, images, icons, exports = vectors.generate()
    guide.generate()
    ratios = fonts.generate(art)
    refresh(Path('webfont/cqwy.css'),r'(\./cqwy-brand\.(?:woff2|woff|ttf))(?=[?"])')
    refresh(Path('webfont/index.html'),r'(?<=href=")(cqwy\.css)')
    subprocess.run(['node','scripts/render.cjs'],input=json.dumps(dict(images=images,icons=icons,previews=vectors.read("previews"))).encode(),check=True)

    assets = [p for p in Path("assets").rglob("*") if p.suffix in ('.html','.json','.png','.svg','.ico')]
    font_files = [p for p in Path("webfont").iterdir() if p.suffix in ('.md','.html','.css','.ttf','.woff','.woff2')]
    archives = [
        package('assets','超强伟业-标志套装',assets),
        package('webfont','cqwy-webfont',[p for p in font_files if p.name!='cqwy-preview.html']),
    ]
    BUNDLE.mkdir(parents=True,exist_ok=True)
    for name in ('logo.svg','favicon.svg','cqwy-inline.css'):
        shutil.copyfile(exports[name],BUNDLE/name)
    vectors.write(BUNDLE/'catalog.json',{k:[v,digest(v)] for k,v in exports.items()})
    catalog={p.as_posix():metadata(p) for p in sorted(assets+font_files+archives)}
    extras={k:v for k,v in exports.items() if v.startswith(('assets/07-','assets/08-'))}
    values={'catalog':catalog,'extraFiles':extras,'brandColors':vectors.read('colors'),
            'brandIcons':icons,'fontRatios':ratios,'brandInks':vectors.read('inks')}
    Path('catalog.js').write_text(''.join('const '+k+' = '+json.dumps(v,ensure_ascii=False,indent=2)+';\n'
                                          for k,v in values.items()),encoding='utf-8')
    refresh(Path('index.html'),r'(?<=")(\./(?:site\.(?:js|css)|catalog\.js|drawing/(?:guide\.(?:css|js)|parameters\.json)|webfont/cqwy\.css|assets/[^"?]+\.svg|downloads/[^"?]+\.zip))')
    subprocess.run([sys.executable,'-B','tests/check.py'],check=True)
    subprocess.run(['node','tests/site.cjs'],check=True)
    subprocess.run([sys.executable,'-B','tests/parameters.py'],check=True)


if __name__=='__main__':
    main()
