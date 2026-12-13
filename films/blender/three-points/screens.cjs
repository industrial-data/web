// Run just the English atlas painter from the original production sources.
const fs=require('node:fs'),path=require('node:path');
const src=path.resolve(__dirname,'work/original/source');
const source=fs.readFileSync(path.join(src,'set.cjs'),'utf8');
const {GlobalFonts}=require('@napi-rs/canvas');
GlobalFonts.registerFromPath('/Library/Fonts/Roboto-Bold.ttf','DejaVu Sans');
process.chdir(path.join(__dirname,'work'));
const definition=source.slice(source.indexOf('function texture()'),source.indexOf('function pivot('));
const paint=new Function('require',source.slice(0,source.indexOf('let root='))+definition+';texture()');
paint(require);
fs.renameSync('dials.png','../assets/displays.png');
process.argv.push('waiting');
paint(require);
fs.renameSync('dials.png','../assets/waiting.png');
