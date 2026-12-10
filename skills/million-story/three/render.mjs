import {createServer} from 'node:http';
import {readFile,mkdtemp,writeFile,rm,realpath} from 'node:fs/promises';
import {resolve,dirname,join,sep,extname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {tmpdir} from 'node:os';
import {spawnSync} from 'node:child_process';
import {chromium} from 'playwright';
const here=dirname(fileURLToPath(import.meta.url));
const [source,output]=process.argv.slice(2);
if(!source||!output)throw Error('Usage: npm run render -- /path/shot.json /path/shot.mp4');
const root=await realpath(dirname(resolve(source)));
const spec=JSON.parse(await readFile(source,'utf8'));
if(!Number.isInteger(spec.frames)||spec.frames<1||spec.frames>2700||!Array.isArray(spec.layers)||!spec.layers.length)throw Error('Invalid frames/layers');
const finite=(x)=>typeof x==='number'&&Number.isFinite(x);
function keys(k,fields){
 if(k===undefined)return;
 if(!Array.isArray(k)||k.some((a,i)=>!Number.isInteger(a.frame)||a.frame<0||a.frame>=spec.frames||(i&&a.frame<=k[i-1].frame)||fields.some(f=>!finite(a[f]))))throw Error('Invalid keyframes: supply every field in ascending frame order');
}
keys(spec.camera,['x','y','zoom']);
for(const l of spec.layers){
 if(typeof l.file!=='string'||!['.png','.webp','.jpg','.jpeg','.svg'].includes(extname(l.file).toLowerCase())||!['x','y','width','height','depth'].every(k=>finite(l[k]))||l.width<=0||l.height<=0||l.depth<=0)throw Error('Invalid flat layer');
 keys(l.keys,['x','y','scale','rotation','opacity']);
}
const types={'.png':'image/png','.webp':'image/webp','.jpg':'image/jpeg','.jpeg':'image/jpeg','.svg':'image/svg+xml'};
const server=createServer(async(req,res)=>{
 try{
  const path=new URL(req.url,'http://localhost').pathname;
  if(path==='/'){res.setHeader('Content-Type','text/html');res.end(await readFile(join(here,'stage.html')));return}
  if(['/three.module.js','/three.core.js'].includes(path)){res.setHeader('Content-Type','text/javascript');res.end(await readFile(join(here,'node_modules/three/build',path.slice(1))));return}
  if(!path.startsWith('/art/'))throw Error('Unknown route');
  const target=await realpath(resolve(root,decodeURIComponent(path.slice(5))));
  if(!target.startsWith(root+sep)||!types[extname(target).toLowerCase()])throw Error('Invalid asset');
  res.setHeader('Content-Type',types[extname(target).toLowerCase()]);res.end(await readFile(target));
 }catch{res.statusCode=404;res.end('Not found')}
});
const tmp=await mkdtemp(join(tmpdir(),'million-flat-'));
let browser;
try{
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
 browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const page=await browser.newPage({viewport:{width:1080,height:1920}});
 await page.goto('http://127.0.0.1:'+server.address().port);
 await page.waitForFunction(()=>typeof window.init==='function');
 await page.evaluate(s=>window.init(s),spec);
 for(let f=0;f<spec.frames;f++){
  const png=await page.evaluate(i=>window.draw(i),f);
  await writeFile(join(tmp,String(f).padStart(6,'0')+'.png'),Buffer.from(png,'base64'));
 }
 const p=spawnSync('ffmpeg',['-v','error','-n','-framerate','30','-i',join(tmp,'%06d.png'),'-c:v','libx264','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-pix_fmt','yuv420p','-preset','slow','-crf','15','-profile:v','high','-maxrate','18M','-bufsize','36M','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',resolve(output)],{stdio:'inherit'});
 if(p.status!==0)throw Error('FFmpeg render failed');
}finally{await browser?.close();server.close();await rm(tmp,{recursive:true,force:true})}
