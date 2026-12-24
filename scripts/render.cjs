// Rasterization and ICO assembly. Each PNG is rendered from the matching vector.
const fs = require('node:fs');
const sharp = require('sharp');
const { images, icons, previews } = JSON.parse(fs.readFileSync(0, 'utf8'));
const png = { compressionLevel: 9 };

async function raster(src, dest, width, supersample = 1) {
  const meta = await sharp(src).metadata();
  const density = 72 * width * supersample / meta.width;
  const data = await sharp(src, {density}).resize(width).png(png).toBuffer();
  fs.mkdirSync(require("node:path").dirname(dest), {recursive:true});
  fs.writeFileSync(dest, data);
  return data;
}

async function iconSet(item) {
  const dir = 'assets/06-头像与网站/' + item.directory + '/';
  await raster(dir + item.avatar, dir + item.avatar.replace('.svg','.png'), 1024, 2);
  for (const [file, size] of [['apple-touch-icon',180],['favicon-192',192],['favicon-512',512]]) {
    await raster(dir + 'web-app.svg', dir + file + '.png', size, 3);
  }
  const sizes = [16,32,48,64,128,256];
  const table = Buffer.alloc(6 + 16 * sizes.length);
  table.writeUInt16LE(1,2);
  table.writeUInt16LE(sizes.length,4);
  const entries = [table];
  let offset = table.length;
  for (const [i,size] of sizes.entries()) {
    const source = size <= 32 ? 'favicon-small.svg' : 'favicon.svg';
    const data = await raster(dir + source, dir + 'favicon-' + size + '.png', size, 4);
    const pos = 6 + 16 * i;
    table[pos] = table[pos+1] = size % 256;
    table.writeUInt16LE(1,pos+4);
    table.writeUInt16LE(32,pos+6);
    table.writeUInt32LE(data.length,pos+8);
    table.writeUInt32LE(offset,pos+12);
    entries.push(data);
    offset += data.length;
  }
  fs.writeFileSync(dir + 'favicon.ico', Buffer.concat(entries));
}

// The caption strips are baked into the templates, so no system fonts are needed.
async function backdrop(template, colors = {}) {
  const base = sharp('source/' + template);
  const changes = new Map();
  for (const [from, to] of Object.entries(colors)) {
    if (from.toLowerCase() !== to.toLowerCase()) {
      changes.set(parseInt(from.slice(1),16), parseInt(to.slice(1),16));
    }
  }
  if (!changes.size) return base;
  const {data,info} = await base.ensureAlpha().raw().toBuffer({resolveWithObject:true});
  for (let i=0; i<data.length; i+=4) {
    const rgb = data.readUIntBE(i,3);
    if (changes.has(rgb)) data.writeUIntBE(changes.get(rgb),i,3);
  }
  return sharp(data,{raw:info});
}

async function sheet({file, template, layers, backgroundColors}) {
  const overlays = [];
  for (const [source,left,top,w,h,shape] of layers) {
    const input = await sharp(source,{density:144}).resize(w,h,{
      fit:'contain',background:'#00000000'
    }).png().toBuffer();
    if (shape === 'circle') {
      const mask = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}"><circle cx="50%" cy="50%" r="50%"/></svg>`);
      const round = await sharp(input).composite([{input:mask,blend:'dest-in'}]).png().toBuffer();
      overlays.push({input:round,left,top});
    } else {
      overlays.push({input,left,top});
    }
  }
  const base = await backdrop(template,backgroundColors);
  await base.composite(overlays).png(png).toFile(file);
}

async function run() {
  for (const row of images) await raster(...row);
  for (const icon of icons) await iconSet(icon);
  for (const preview of previews) await sheet(preview);
}
run().catch(error => {console.error(error); process.exitCode = 1;});
