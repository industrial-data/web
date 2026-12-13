// Invoke the existing English chart and typesetting functions without its camera decoder.
const fs = require('node:fs')
const path = require('node:path')
const { once } = require('node:events')
const { spawn } = require('node:child_process')
const { createCanvas, GlobalFonts, ImageData } = require('@napi-rs/canvas')
const transitions = require('./transitions.cjs')
const original = process.env.ORIGINAL || path.resolve(__dirname, '../../three-points')
const portrait=process.argv.includes('--portrait')
const outputSize=portrait?'1080x1920':'1920x1080'
const src = path.join(original, 'source',portrait?'vertical':'')
// The Spanish dub keeps the chart artwork and uses the Spanish film's closing card.
const captionFile = process.env.THREE_POINTS_ES_CUES
const spanishCredits = captionFile && !portrait &&
  require(path.join(src, 'timeline.json'))[Number(process.argv[2])][2] === 'end'
const resolve = id => id === './cues.json' && captionFile
  ? require(captionFile)
  : id === './fonts.cjs' && spanishCredits ? require(path.join(src, 'es', id))
  : id.startsWith('.') ? require(path.join(src, id)) : require(id)
let source = fs.readFileSync(path.join(src, spanishCredits ? 'es/edit.cjs' : 'edit.cjs'), 'utf8')
if (captionFile && portrait) source = source.replace('   /   PLANT MANAGER', '   /   DIRECTORA DE PLANTA')
const end = source.indexOf('const srcX=')
if(end < 0) throw Error('Review the updated English editor before using this adapter')
// Only change the outer envelope of each graphic. The data animation, cue
// lookup and character performances keep using the original frame clock.
const envelope = portrait ? 'ease' : 'ft'
const declaration = 'const '+envelope+'='
if (!source.includes(declaration)) throw Error('Missing graphics envelope: '+envelope)
source = source.slice(0,end).replace(declaration,'const originalEnvelope=')
for (const [file,alias] of [
  ['/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf','Barlow Condensed'],
  ['/Library/Fonts/Roboto-Regular.ttf','Inter'], ['/Library/Fonts/Roboto-Bold.ttf','Space Grotesk'],
  ['/System/Library/Fonts/Supplemental/Courier New Bold.ttf','DM Mono']
]) if(fs.existsSync(file)) GlobalFonts.registerFromPath(file,alias)
// Override only the model inserts, before either editor draws the original captions.
const layout = portrait ? 'portrait:true, space:stage, display:disp, gold:amber' : 'space, header, display, gold'
const inserts = `
  ${portrait ? 'const ease = (x,L,d=.22) => originalEnvelope(x,L,Math.max(d,.4))'
    : 'const ft = (x,a,b,d=.48) => originalEnvelope(x,a,b,Math.max(d,.5))'}
  const paint = makeCharts({${layout}, c, data, createCanvas, fade, mono, cap,
    rect, dot, line, path, glow, zone, ramp, mix, e, out, white, gray, ice, edl})
  const originalScene = scene
  scene = (fx,x,L) => {
    if (paint(t,fx)) return
    // These graphics have a hard edge or an unanimated background tint.
    const opacity = fx === 'hook' ? e((L-x)/.4)
      : ${portrait ? "fx === 'end' ? e(x/.5)" : "fx === 'title' || fx === 'tags' ? ft(x,0,L)"} : 1
    fade(opacity, () => originalScene(fx,x,L))
  }
`
const {cv, draw, edl} = new Function('require', 'makeCharts',
  source + inserts + '\nreturn {cv,draw,edl}'
)(resolve, require('./model-charts.cjs'))

async function edit() {
  const shot = Number(process.argv[2])
  const sizes = JSON.parse(process.argv[3])
  const file = process.argv[4]
  const first = Math.round(edl[shot][0] * 24)
  const last = Math.round(edl[shot+1][0] * 24)
  const mixPicture = transitions(createCanvas,portrait,shot,first,last)
  // The pipe starts with the adjacent edge frames, followed by this shot.
  const plane = () => {
    const [w,h] = sizes.shift()
    return {canvas:createCanvas(w,h), image:new ImageData(w,h)}
  }
  const previous = shot > 0 ? plane() : null
  const next = shot+2 < edl.length ? plane() : null
  const current = plane()
  const edges = [previous,next].filter(Boolean)
  const ff = spawn(process.env.FFMPEG || 'ffmpeg',[
    '-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',outputSize,'-r','24','-i','-',
    '-filter_threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an',
    // Keep MP4 edit-list durations exact even when the last picture is a B-frame.
    '-movie_timescale','24000',
    '-c:v','libx264','-preset',captionFile && !portrait ? 'fast' : 'veryfast','-threads','3',
    '-crf',process.env.CRF || (portrait?'17':captionFile?'19':'18'),
    ...(captionFile && !portrait ? ['-maxrate','2350k','-bufsize','3200k'] : []),
    '-g','48','-frames:v',String(last-first),file
  ],{stdio:['pipe','ignore','inherit']})
  const done=once(ff,'close')
  let frame=first, pos=0
  for await (const chunk of process.stdin) {
    for(let i=0; i<chunk.length;) {
      const {canvas,image:im} = edges[0] || current
      const n=Math.min(im.data.length-pos,chunk.length-i)
      im.data.set(chunk.subarray(i,i+n),pos)
      pos+=n; i+=n
      if(pos===im.data.length) {
        pos=0
        canvas.getContext('2d').putImageData(im,0,0)
        if (edges.length) { edges.shift(); continue }
        draw(frame/24,mixPicture(frame,canvas,previous?.canvas,next?.canvas),shot)
        if (!ff.stdin.write(cv.data())) await once(ff.stdin,'drain')
        frame++
      }
    }
  }
  ff.stdin.end()
  const [code] = await done
  if (code || frame!==last || pos) throw Error('Incomplete edit '+[shot,frame,last,code])
}
edit().catch(error=>{console.error(error);process.exit(1)})
