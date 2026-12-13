// Localize only the final paint call. Source identifiers, measurements, plot
// coordinates, animation keys and the original camera timing stay unchanged.
// Texture generators run in separate processes, including the first film's
// original set builder, which otherwise never registers the lettering fonts.
require('../films/three-points/source/es/fonts.cjs')
const {languages,labels}=require('./i18n/film-graphics.json')
const code=process.env.FILM_LANG, index=languages.indexOf(code)
if(index<0) throw Error('Unsupported film language '+code)
const font={ja:'Hiragino Sans',zh:'Hiragino Sans GB',hi:'Kohinoor Devanagari'}[code]
const western=!font
const proper=/^(?:East Quay|IndustrialData\.org|Elena Marín|Ruth Shaw|Tom Ellis|Maya Ellis|Maya & Tom Ellis|Leo Grant|Maya Ellis • Leo Grant .+|Mowbray et al\..+|Vallerio, del Rio Chanona .+|Reaction Chemistry & Engineering .+|Digital Chemical Engineering .+|DOI .+|doi\.org\/.+|10\.\d+\/.+|Ind\. Eng\. Chem\. Res\..+|J\. Process Control .+|Arzac-Garmendia et al\..+)$/i
const identifiers=/^(?:(?:OC|TempC?|FlowC|PressureC|T|EQ \/ |PT )\d+|VapourPressure)$/
function translate(raw){
  let key=String(raw).trim().replace(/\s+/g,' ')
  if(key==='17.50')return '17:50'
  if(proper.test(key)||identifiers.test(key)) return key
  if(key==='A N I N D U S T R I A L A I F I L M') key='AN INDUSTRIAL AI FILM'
  if(key==='E A S T Q U A Y / F I L M I I I') key='EAST QUAY / FILM III'
  let n
  key=key.replace(/^(FEED|COLUMN|REFLUX|STEAM|PRODUCT|TRANSFER|BATCH) (\d+)$/,(_,name,id)=>{
    n=id; return name+' #'
  }).replace(/^(\d+) SAMPLE$/,(_,id)=>{n=id;return '# SAMPLE'})
  if(labels[key]){
    const value=labels[key][index]
    if(!value)throw Error('Missing '+code+' translation for '+key)
    return n?value.replace('#',n):value
  }
  if(/\d+ std m³\/h$/.test(key)&&!/[A-Za-z]{2}/.test(key.split(' std')[0])){
    key=key.replace('std m³/h',labels['FLOW / std m³/h'][index].split(' / ')[1])
  }else if(/[a-z]{2}/i.test(key.replace(/\bmin\b/g,'')))throw Error('Untranslated '+code+' text: '+key)
  if(/^\d+,\d{3}$/.test(key)) return Number(key.replace(',','')).toLocaleString(code)
  if(western)key=key.replace(/(\d)\.(?=\d)/g,'$1,')
  return key
}

function bindText(ctx,kind){
  const original=ctx.fillText.bind(ctx)
  ctx.fillText=(raw,x,y,limit=1920)=>{
    const text=translate(raw)
    const source=ctx.font, size=parseFloat(source.match(/([\d.]+)px/)[1])
    const originalWidth=ctx.measureText(String(raw)).width
    const bold=!source.includes('Normal')
    const face=font || (/Mono/.test(source)?'Mono':bold?'Fuerte':'Normal')
    ctx.save()
    ctx.font=(bold&&font?'600 ':'')+size+'px "'+face+'", "Titular"'
    if(font)ctx.letterSpacing='0px'
    const align=ctx.textAlign
    const w=kind==='screens'?768:kind==='short'?1080:1920
    const max=align==='right'?x:align==='center'?2*Math.min(x,w-x):w-x
    if(x>0)limit=Math.min(limit,max-(kind==='screens'?27:18))
    // Preserve the allocated column when adjacent chart labels share a line.
    if(kind==='screens'){
      if(size<=15)limit=Math.min(limit,205)
      if(String(raw).startsWith('BATCH   '))limit=Math.min(limit,184)
    }else if(kind!=='poster' && size<60 && x!==0){
      limit=Math.min(limit,Math.max(112,originalWidth*1.23+24))
    }
    original(text,x,y,Math.max(1,limit))
    ctx.restore()
  }
}
module.exports={bindText,translate}
