// Repaint the atlas tiles used by the Blender materials, including physical props.
const path=require('node:path'),fs=require('node:fs')
const {createCanvas,GlobalFonts}=require('@napi-rs/canvas')
const terms=require('../scripts/i18n/film-graphics.json')
require('../films/three-points/source/es/fonts.cjs')
const base=path.join(__dirname,'../films/blender')
const special={}
for(const row of `
# SAMPLE|MUESTRA #|PROBE #
04 TRIALS|04 PRUEBAS|04 VERSUCHE
08.00 / Main gate|08:00 / Entrada principal|08:00 / Haupttor
40 000 L / EMPTY|40 000 L / VACÍO|40 000 L / LEER
A measured score of 0.90 or higher|La validación exige una puntuación|Für die Validierung muss der
is required for validation trials.|medida de al menos 0,90.|Messwert mindestens 0,90 betragen.
AGITATOR / TORQUE N·m|AGITADOR / PAR N·m|RÜHRWERK / DREHMOMENT N·m
APPRENTICESHIP|FORMACIÓN DUAL|AUSBILDUNG
AUTO|AUTO|AUTO
AWAITING LAB RESULT|ESPERANDO EL RESULTADO|LABORERGEBNIS AUSSTEHEND
AWAITING LAB RELEASE|PENDIENTE DE AUTORIZACIÓN DEL LABORATORIO|LABORFREIGABE AUSSTEHEND
BATCH #|LOTE #|CHARGE #
BATCH 12 / 34 / 71 • RUN PROGRESS|LOTE 12 / 34 / 71 • PROGRESO|CHARGEN 12 / 34 / 71 • VERLAUF
BATCH 71 / RESIDUAL SOLVENT|LOTE 71 / DISOLVENTE RESIDUAL|CHARGE 71 / RESTLÖSUNGSMITTEL
BATCH HISTORY / SOLVENT IN SOLIDS|LOTES / DISOLVENTE EN SÓLIDOS|CHARGEN / LÖSUNGSMITTEL IM FESTSTOFF
BATCHES 01 – 71|LOTES 01 – 71|CHARGEN 01 – 71
BEST OF THREE|MEJOR DE TRES|BESTER VON DREI
COATING / PILOT|RECUBRIMIENTO / PILOTO|BESCHICHTUNG / PILOTANLAGE
COATING / PRODUCTION|RECUBRIMIENTO / PRODUCCIÓN|BESCHICHTUNG / PRODUKTION
COATINGS / REV 04 • APPROVED|RECUBRIMIENTOS / REV. 04 • APROBADO|BESCHICHTUNG / REV. 04 • FREIGEGEBEN
COLUMN #|COLUMNA #|KOLONNE #
CONSOLE 04 / CONTROL|CONSOLA 04 / CONTROL|KONSOLE 04 / STEUERUNG
COST THRESHOLD 70.00 %|UMBRAL DE RENTABILIDAD 70,00 %|GEWINNSCHWELLE 70,00 %
Check the feed before changing speed.|Comprobar la carga antes de cambiar la velocidad.|Vor Drehzahländerung Einsatzstoff prüfen.
DIMENSIONS / FLOW × TEMPERATURE|CAUDAL × TEMPERATURA|DURCHFLUSS × TEMPERATUR
DRYER / TEMPERATURE °C|SECADOR / TEMPERATURA °C|TROCKNER / TEMPERATUR °C
Did the cake come in wetter?|¿Entró más húmeda la torta?|War der Filterkuchen feuchter?
EAST QUAY / MAIN GATE|EAST QUAY / ENTRADA PRINCIPAL|EAST QUAY / HAUPTTOR
EAST QUAY / BATCH DRYER|EAST QUAY / SECADOR POR LOTES|EAST QUAY / CHARGENTROCKNER
EAST QUAY / DEVELOPMENT|EAST QUAY / DESARROLLO|EAST QUAY / ENTWICKLUNG
EAST QUAY / LAB|EAST QUAY / LAB.|EAST QUAY / LABOR
EAST QUAY / LABORATORY|EAST QUAY / LABORATORIO|EAST QUAY / LABOR
EAST QUAY / PROCESS DEVELOPMENT|EAST QUAY / DESARROLLO DE PROCESOS|EAST QUAY / VERFAHRENSENTWICKLUNG
EAST QUAY / QUALITY CONTROL|EAST QUAY / CONTROL DE CALIDAD|EAST QUAY / QUALITÄTSKONTROLLE
FEED #|ALIMENTACIÓN #|ZULAUF #
FINAL ASSAY / HIGH SOLVENT|ANÁLISIS FINAL / EXCESO DE DISOLVENTE|ENDANALYSE / GEHALT ZU HOCH
FRIDAY / FINAL SAMPLE|VIERNES / MUESTRA FINAL|FREITAG / LETZTE PROBE
HISTORIAN / SAMPLES|HISTÓRICO / MUESTRAS|ARCHIV / PROBEN
HOLD|RETENIDO|GESPERRT
INDUCTION / MONDAY|BIENVENIDA / LUNES|EINFÜHRUNG / MONTAG
LAB / FINAL SOLVENT %|LAB. / DISOLVENTE FINAL %|LABOR / RESTGEHALT %
LAB / SAMPLE 04|LAB. / MUESTRA 04|LABOR / PROBE 04
LAB CONFIRMED / PILOT ONLY|CONFIRMADO / SOLO PILOTO|LABORBESTÄTIGUNG / NUR PILOTANLAGE
LAB RELEASE REQUIRED|REQUIERE AUTORIZACIÓN DEL LABORATORIO|LABORFREIGABE ERFORDERLICH
MATERIAL AVAILABLE|MATERIAL DISPONIBLE|MATERIAL VERFÜGBAR
NIGHT SHIFT|TURNO DE NOCHE|NACHTSCHICHT
NO DATA|SIN DATOS|KEINE DATEN
NO PRIOR RUNS|SIN ENSAYOS PREVIOS|KEINE FRÜHEREN VERSUCHE
OPERATIONS|OPERACIONES|BETRIEB
OPERATIONS / UNIT 07|OPERACIONES / UNIDAD 07|BETRIEB / ANLAGE 07
Operations|Operaciones|Betrieb
PENDING|PENDIENTE|AUSSTEHEND
PILOT / EXPERIMENTS|PILOTO / ENSAYOS|PILOTANLAGE / VERSUCHE
PROCESS / 07|PROCESO / 07|PROZESS / 07
PRODUCT #|PRODUCTO #|PRODUKT #
PRODUCT PURITY IN SPEC|PUREZA CONFORME|PRODUKTREINHEIT IN DER SPEZIFIKATION
PRODUCTION / T–04|PRODUCCIÓN / T–04|PRODUKTION / T–04
Pilot review|Revisión del piloto|Pilotversuch
REFLUX #|REFLUJO #|RÜCKLAUF #
RELATIVE / %|RELATIVA / %|RELATIV / %
RETAIN|RESERVA|RÜCKSTELLMUSTER
SHIFT / STATUS|TURNO / ESTADO|SCHICHT / STATUS
SHIFT HANDOVER / MAYA ELLIS|RELEVO DE TURNO / MAYA ELLIS|SCHICHTÜBERGABE / MAYA ELLIS
STEAM #|VAPOR #|DAMPF #
TRANSFER #|TRASVASE #|TRANSFER #
TREND / 24 H|TENDENCIA / 24 H|VERLAUF / 24 H
TREND / 7D|TENDENCIA / 7 DÍAS|VERLAUF / 7 TAGE
TRIAL / RELEASE|PRUEBA / AUTORIZACIÓN|VERSUCH / FREIGABE
TRIAL MEAN / 3 SHIFTS|MEDIA DE LA PRUEBA / 3 TURNOS|VERSUCHSMITTEL / 3 SCHICHTEN
UNIT 07 / DISTILLATION|UNIDAD 07 / DESTILACIÓN|ANLAGE 07 / DESTILLATION
UNIT 07 / UTILITIES|UNIDAD 07 / SERVICIOS|ANLAGE 07 / VERSORGUNG
YIELD / SAMPLE 029|RENDIMIENTO / MUESTRA 029|AUSBEUTE / PROBE 029
`.trim().split('\n')){
  const [key,es,de]=row.split('|')
  special[key]={es,de}
}
function atlas(lang,film){
  const dir=path.join(__dirname,'media/localized',lang,'sets',String(film))
  fs.mkdirSync(dir,{recursive:true})
  const font={ja:'Hiragino Sans',zh:'Hiragino Sans GB',hi:'Kohinoor Devanagari'}[lang]
  let p
  function bind(ctx){
    p=ctx
    const paint=p.fillText.bind(p)
    p.fillText=(raw,x,y)=>{
      let key=String(raw).trim().replace(/\s+/g,' '),n
      key=key.replace(/^(FEED|COLUMN|REFLUX|STEAM|PRODUCT|TRANSFER|BATCH) (\d+)$/,(_,s,id)=>{n=id;return s+' #'})
        .replace(/^(\d+) SAMPLE$/,(_,id)=>{n=id;return '# SAMPLE'})
      let s=special[key]?.[lang]??terms.labels[key]?.[terms.languages.indexOf(lang)]
      if(!s){
        if(!/^(?:EAST QUAY|PT 701|T\d+|EQ \/ \d+|T–04 .+|[\d. ]+(?:%|min)?|—)$/.test(key))throw Error(key)
        s=['fr','es','de','it','pt-br'].includes(lang)?key.replace(/(\d)\.(?=\d)/g,'$1,'):key
      }
      if(n)s=s.replace('#',n)
      p.save()
      const px=Number(p.font.match(/(\d+)px/)[1])
      p.font=font?'600 '+px+'px "'+font+'", "Titular"':px+'px Fuerte'
      let max=768-x-24
      if(px<=16||key==='BATCH #'&&px<30)max=Math.min(max,188)
      if(px>=100 && x>140){p.textAlign='center';x=384;max=526}
      paint(s,x,y,max)
      p.restore()
    }
  }
  function save(key){fs.writeFileSync(path.join(dir,key+'.png'),p.canvas.toBuffer('image/png'))}
  if(film===1){
    const src=fs.readFileSync(path.join(base,'three-points/work/original/source/set.cjs'),'utf8')
    const fn=src.slice(src.indexOf('function texture()'),src.indexOf('function pivot(')).replace("p=cv.getContext('2d');","p=cv.getContext('2d');bind(p);").replace("fs.writeFileSync('dials.png',cv.toBuffer('image/png'))",'')
    const draw=new Function('createCanvas','bind','process',src.slice(src.indexOf('const {sin'),src.indexOf('let root='))+fn+';texture()')
    draw(createCanvas,bind,{argv:[]});save('displays')
    draw(createCanvas,bind,{argv:['waiting']});save('waiting')
  }else{
    const src=path.join(base,'..',film===2?'ten-high':'the-fourth-point','source')
    const code=fs.readFileSync(path.join(src,'screens.cjs'),'utf8').replace(/^if\(process.env.FILM_GRAPHICS\).*$/m,'bind(p)')
    new Function('require','bind',code)(id=>id==='fs'?{writeFileSync(file){
      const name=path.basename(file,'.raw')
      save(({history:'displays',hold:'waiting'})[name]||name)
    }}:id==='../work/fonts.cjs'?null:id.startsWith('.')?require(path.join(src,id)):require(id),bind)
  }
}
for(const film of [1,2,3])for(const lang of process.argv.slice(2))atlas(lang,film)
