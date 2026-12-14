// East Quay channel art. Run with the video kit in media/upload and the
// uncaptioned Blender frames in work/frames. Requires ffmpeg, sharp, and
// @napi-rs/canvas with the macOS DIN Condensed font.
const { execFileSync } = require('node:child_process')
const fs = require('node:fs')
const path = require('node:path')
const { createCanvas, loadImage, GlobalFonts } = require('@napi-rs/canvas')
const sharp = require('sharp')

const lang=process.argv[2]||''
const lines=require('./cover_lines.json')[lang]
if(lang&&!lines)throw Error(lang)
const face={ja:'Hiragino Sans',zh:'Hiragino Sans GB',hi:'Kohinoor Devanagari'}[lang]
const dir = path.join(__dirname, 'thumbnails',lang)
const slugs = ['three-points', 'ten-high', 'the-fourth-point']
const navy = '#041524', cream = '#fff9ec', gold = '#ffb64f'
const names = [...slugs, ...slugs.map(s => s + '-short')].map((s, i) => '0' + (i + 1) + '-' + s)

// Keep the original frame shapes and crop away only the letterbox and labels.
async function still(file) {
  return loadImage(await sharp(file).modulate({ saturation: 1.15, brightness: 1.045 })
    .sharpen({ sigma: 1, m1: 0.6, m2: 1.4 }).png().toBuffer())
}
function plate(film, frame) {
  return still(path.join(__dirname, '../films/blender', slugs[film-1],
    'work/frames/view-' + String(frame).padStart(4, '0') + '.jpg'))
}
function movie(cut, second) {
  const file = path.join(__dirname, 'media/upload', names[cut - 1] + '.mp4')
  const crop = cut <= 3 ? ['-vf', 'crop=1920:802:0:138'] : []
  return still(execFileSync(process.env.FFMPEG || 'ffmpeg', ['-v', 'error', '-ss',
    String(second), '-i', file, '-frames:v', '1', ...crop, '-f', 'image2pipe',
    '-vcodec', 'png', '-'], { maxBuffer: 16 * 1024 * 1024 }))
}

function layer(w, h) {
  const ctx = createCanvas(w * 2, h * 2).getContext('2d')
  ctx.scale(2, 2)
  ctx.imageSmoothingQuality = 'high'
  return ctx
}
function imageAt(ctx, pic, at, center, top, height) {
  const width = height * pic.width / pic.height
  ctx.drawImage(pic, center - at * width, top, width, height)
}
function fade(ctx, axis, from, to) {
  const g = axis === 'x' ? ctx.createLinearGradient(from,0,to,0) : ctx.createLinearGradient(0,from,0,to)
  g.addColorStop(0, '#0000')
  g.addColorStop(1, '#000')
  ctx.save()
  ctx.globalCompositeOperation = 'destination-out'
  ctx.fillStyle = g
  ctx.fillRect(0,0,ctx.canvas.width/2,ctx.canvas.height/2)
  ctx.restore()
}
function overlay(ctx, src) {
  ctx.drawImage(src.canvas, 0, 0, src.canvas.width / 2, src.canvas.height / 2)
}
function line(ctx, text, x, y, width, height, ink, align) {
  ctx.save()
  ctx.font = face ? 'bold 220px "' + face + '"' : 'bold 220px "DIN Condensed"'
  ctx.letterSpacing = face ? '0px' : '1px'
  const t = ctx.measureText(text)
  const scale = height / (lang ? t.actualBoundingBoxAscent+t.actualBoundingBoxDescent : ctx.measureText('H').actualBoundingBoxAscent)
  const sx = Math.min(width / t.width, scale * 1.12)
  ctx.translate(align === 'center' ? x - t.width * sx / 2 : x, y + (lang ? t.actualBoundingBoxAscent*scale : height))
  ctx.scale(sx, scale)
  ctx.shadowColor = '#010911e0'
  ctx.shadowOffsetY = 9
  ctx.shadowBlur = 20
  ctx.fillStyle = ink
  ctx.fillText(text, 0, 0)
  ctx.restore()
}

function wide(i, face, back, mark) {
  const ctx = layer(1920,1080), hero = layer(1920,1080), scene = layer(1920,1080)
  ctx.fillStyle = navy
  ctx.fillRect(0,0,1920,1080)
  const first = i === 0
  const focus = [0.405, 0.532, 0.455][i]
  imageAt(hero, face, focus, first ? 466 : 1470, 0, 1130)
  fade(hero,'x',first ? 690 : 1180,first ? 1040 : 945)
  overlay(ctx, hero)
  if (first) imageAt(scene, back, .515, 1420, 0, 770)
  if (i === 1) imageAt(scene, back, .51, 470, -17, 691)
  if (i === 2) imageAt(scene, back, .498, 504, 0, 520)
  fade(scene,'x',first ? 1190 : 895,first ? 800 : 1080)
  fade(scene,'y',[310,360,435][i],[650,652,520][i])
  overlay(ctx, scene)
  const msg = lines ? lines[i] : [['HIT 70%', 'OR SHUT DOWN'], ['71 BATCHES.', '1 MISSING INPUT.'], ['40,000 LITRES', 'AT STAKE']][i]
  const x = first ? 939 : 76
  line(ctx, msg[0], x, 523, 930, 192, gold)
  line(ctx, msg[1], x, 758, 930, 188, cream)
  ctx.drawImage(mark, 1770, 48, 101, 101)
  return ctx
}
function tall(i, face, back, mark) {
  const ctx = layer(1080,1920), hero = layer(1080,1920), scene = layer(1080,1920)
  ctx.fillStyle = navy
  ctx.fillRect(0,0,1080,1920)
  imageAt(hero, face, [.403,.433,.502][i], 535, 0, 1200)
  fade(hero,'y',730,1198)
  overlay(ctx, hero)
  if (i === 0) scene.drawImage(back, 0, 624, 1080, 470, -55, 1375, 1190, 518)
  if (i === 1) imageAt(scene, back, .46, 540, 1260, 740)
  if (i === 2) imageAt(scene, back, .498, 540, 1370, 564)
  fade(scene,'y',i === 2 ? 1450 : 1570, i === 2 ? 1370 : 1340)
  overlay(ctx,scene)
  const msg = lines ? lines[i+3] : [['IT MEASURES','NOTHING.'],['5.28% SOLVENT','SHIP OR HOLD?'],['3 TRIES.','3 MISSES.']][i]
  line(ctx, msg[0], 540, 920, 946, 180, cream, 'center')
  line(ctx, msg[1], 540, 1146, 946, 202, gold, 'center')
  ctx.drawImage(mark, 53, 78, 100, 100)
  return ctx
}
async function make() {
  if (!GlobalFonts.families.some(f => f.family === 'DIN Condensed')) throw Error('DIN Condensed required')
  fs.mkdirSync(dir, {recursive:true})
  const mark = await loadImage(path.join(__dirname, 'channel/watermark.png'))
  const elena = await plate(1,105), rack = await plate(3,3504)
  const sources = [
    [elena, await plate(1,9)], [await movie(2,225.7), lang ? await still(path.join(__dirname,'media/localized',lang,'sets/2/wide-5.jpg')) : await movie(2,24.5)],
    [await movie(3,257.2), rack], [elena, await movie(4,37.5)],
    [await movie(2,228.8),await movie(2,266)], [await movie(3,274),rack],
  ]
  const proof = []
  for (const [k, pair] of sources.entries()) {
    const short = k >= 3
    const ctx = (short ? tall : wide)(k % 3, ...pair, mark)
    const file = path.join(dir,names[k] + '.jpg')
    const info = await sharp(ctx.canvas.toBuffer('image/png')).jpeg({quality:92, chromaSubsampling:'4:4:4'}).toFile(file)
    // Keep English listing covers separate from the original playback stills.
    if(!lang && !short){
      const cover = path.join(__dirname, '../films', slugs[k], 'watch/cover.webp')
      await sharp(file).resize(1440).webp({quality:84}).toFile(cover)
    } else if(lang || k >= 4){
      const suffix = lang ? '-' + lang : ''
      const poster=path.join(__dirname,'../films',slugs[k%3],'watch',(short?'short':'widescreen')+suffix+'.webp')
      await sharp(file).resize(short?720:1440).webp({quality:84}).toFile(poster)
    }
    console.log(names[k], info.width, info.height, info.size)
    const input = await sharp(file).resize(432).png().toBuffer()
    proof.push({input, left: 16 + 448*(k%3), top: short ? 275 : 16})
  }
  await sharp({create:{width:1360,height:1059,channels:3,background:'#e9e9e7'}})
    .composite(proof).jpeg({quality:93}).toFile(path.join(dir,'preview.jpg'))
}
make().catch(error => { console.error(error); process.exitCode = 1 })
