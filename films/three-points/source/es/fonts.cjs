const {GlobalFonts}=require('@napi-rs/canvas'),fs=require('fs')
for(const [file,alias] of [['/Library/Fonts/Roboto-Bold.ttf','Fuerte'],['/Library/Fonts/Roboto-Regular.ttf','Normal'],['/System/Library/Fonts/Supplemental/Arial Bold.ttf','Titular'],['/System/Library/Fonts/Supplemental/Courier New Bold.ttf','Mono']]) {
 const local=__dirname+'/fonts/'+file.split('/').pop()
 if(!GlobalFonts.registerFromPath(fs.existsSync(local)?local:file,alias))throw Error(file)
}
