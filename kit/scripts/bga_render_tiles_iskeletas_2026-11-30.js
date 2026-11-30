const {chromium}=require('playwright');
const S=4.0; // px per svg unit
(async()=>{const b=await chromium.launch();
const W=6345.5120632,H=751.9089037; const TW=800; // units per tile
const p=await b.newPage({viewport:{width:Math.ceil(TW),height:Math.ceil(H)},deviceScaleFactor:S});
const fs=require('fs');let svg=fs.readFileSync('/tmp/claude-0/sv/isk.svg','utf8');
for(let x0=0,i=0;x0<W;x0+=TW,i++){
 const w=Math.min(TW,W-x0);
 const s2=svg.replace(/<svg([^>]*?)width="[^"]+" height="[^"]+"([^>]*?)viewBox="[^"]+"/,`<svg$1width="${w}" height="${H}"$2viewBox="${x0} 0 ${w} ${H}"`);
 fs.writeFileSync('/tmp/claude-0/t.svg',s2);
 await p.setViewportSize({width:Math.ceil(w),height:Math.ceil(H)});
 await p.goto('file:///tmp/claude-0/t.svg');await p.waitForTimeout(1500);
 await p.screenshot({path:`/tmp/claude-0/tile_${i}.png`,omitBackground:true,clip:{x:0,y:0,width:w,height:H}});
 console.log(i,x0,w);}
await b.close();})();
