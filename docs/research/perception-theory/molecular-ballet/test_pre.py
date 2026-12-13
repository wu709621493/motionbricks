from pathlib import Path
import re, subprocess, tempfile, json
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
html=root/'Molecular_Ballet_PRE.html'
model=re.search(r'<script id="model">(.*?)</script>',html.read_text(),re.S).group(1)
checks=r'''
const assert=require('assert');const MB=require('./model.js');
const nearly=(a,b,e=1e-9)=>assert(Math.abs(a-b)<e,`${a} != ${b}`);
const opt={translation:true,rotation:true,vibration:true,vibmode:'all'};
let n=0;
for(let t=0;t<=20;t+=.071){
const s=MB.state(t,opt),d=MB.state(t,opt,2.5); MB.com(s.world).forEach((x,i)=>nearly(x,s.T[i]));
MB.com(MB.frame(s,'com')).forEach(x=>nearly(x,0));MB.frame(s,'atom')[1].forEach(x=>nearly(x,0));MB.com(MB.frame(s,'body')).forEach(x=>nearly(x,0));
for(let i=1;i<=2;i++)nearly(MB.norm(MB.sub(s.world[i],s.world[0])),i===1?s.r1:s.r2);
const v=MB.sub(s.world[1],s.world[0]),w=MB.sub(s.world[2],s.world[0]);nearly(Math.acos(MB.dot(v,w)/(MB.norm(v)*MB.norm(w)))*180/Math.PI,s.angle);
for(const mode of ['translation','rotation']){const a=MB.state(t,{translation:mode==='translation',rotation:mode==='rotation',vibration:false,vibmode:'all'});nearly(MB.norm(MB.sub(a.world[1],a.world[0])),.9578);nearly(MB.norm(MB.sub(a.world[2],a.world[0])),.9578);nearly(a.angle,104.4776);}
for(const mode of ['sym','bend','asym']){const a=MB.state(t,{translation:false,rotation:false,vibration:true,vibmode:mode});if(mode==='sym')nearly(a.r1,a.r2);if(mode==='bend'){nearly(a.r1,.9578);nearly(a.r2,.9578)}if(mode==='asym')nearly(a.r1+a.r2,2*.9578);}
for(const k of ['oblique','front','side','top']){const c=MB.camera(k),side=MB.secondary(c);nearly(MB.norm(c.z),1);nearly(MB.dot(c.x,c.z),0);nearly(MB.dot(c.y,c.z),0);nearly(MB.dot(c.z,side.z),0);}
assert(d.r1>0&&d.r2>0);n++;}
console.log(`PASS: numerical invariants across ${n} time samples; COM, atom anchors, rigid geometry, vibrational mode patterns, orthogonal cameras.`);
'''
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'model.js').write_text(model);(p/'test.js').write_text(checks)
 report=[subprocess.check_output(['node',str(p/'test.js')],text=True).strip()]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1200,'height':900},accept_downloads=True)
 errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
 page.set_content(html.read_text());assert page.locator('#mainview circle').count()>=3
 assert page.locator('#sideview circle').count()>=3
 page.locator('#time').fill('3.4');bond=page.locator('#bond1').inner_text();
 page.locator('#preset').select_option('fun');assert '2.5×' in page.locator('#status').inner_text();assert page.locator('#bond1').inner_text()==bond
 page.locator('#preset').select_option('control');assert page.locator('#sidepanel').is_hidden() and page.locator('#depthpanel').is_hidden()
 page.locator('#preset').select_option('teaching');assert page.locator('#sidepanel').is_visible()
 page.locator('#frame').select_option('atom');page.locator('#camera').select_option('top');page.locator('#question').click();assert page.locator('#depthpanel').is_hidden();assert page.locator('#check').is_enabled();page.locator('#check').click();assert '正確答案' in page.locator('#quiz').inner_text();assert page.locator('#depthpanel').is_visible()
 page.locator('#time').fill('4.2');assert page.locator('#check').is_disabled()
 with page.expect_download() as event:page.locator('#export').click()
 data=json.loads(Path(event.value.path()).read_text());assert data['reference_frame']=='atom';assert all(abs(x)<1e-9 for x in data['model_frame'][1]);assert 'not MD' in data['provenance']
 page.locator('#play').click();page.wait_for_timeout(300);page.locator('#play').click();assert float(page.locator('#time').input_value())>4.2
 page.locator('#reset').click();assert page.locator('#time').input_value()=='0';page.locator('#frame').select_option('lab');page.locator('#camera').select_option('oblique');page.screenshot(path='/tmp/mb_desktop.png',full_page=True)
 page.set_viewport_size({'width':390,'height':844});page.screenshot(path='/tmp/mb_mobile.png',full_page=True);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors
 browser.close()
 report.append('PASS: Chromium UI checks — presets, dual view, amplitude isolation, camera/reference selection, quiz invalidation, JSON export, playback/reset, 390px layout (no horizontal overflow); no browser runtime errors.')
report.append('Limitations: tests verify synthetic kinematics and interface behavior only, not physical dynamics, accessibility with assistive technology, real-world learning gains or AI speedups.')
(root/'test_results.txt').write_text('\n'.join(report)+'\n');print('\n'.join(report))
