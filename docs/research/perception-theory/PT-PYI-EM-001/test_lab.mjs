import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const html=fs.readFileSync('Excuse-Me-Lab.html','utf8');
const code=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const elements={};
class Elem {
 constructor(value=''){this.defaultValue=value;this.value=value;this.attrs={};this.events={};this.dataset={};this.style={};this.classList={toggle(){}}}
 addEventListener(key,fn){this.events[key]=fn}
 setAttribute(k,v){this.attrs[k]=v}
 getBoundingClientRect(){return {width:this.clientWidth,left:0}}
 setPointerCapture(){}
}
for (const m of html.matchAll(/<[^<>]*\bid="([^"]+)"[^<>]*>/g)){
  assert(!elements[m[1]]);elements[m[1]]=new Elem(m[0].match(/value="([^"]+)"/)?.[1]||'');
}
const presets = [0,25,50].map(k=>{const b=new Elem();b.dataset.k=String(k);return b});
const svg=elements.curve;
svg.clientWidth=560;svg.clientHeight=210;
const context={document:{getElementById(id){assert(elements[id]);return elements[id]},querySelectorAll(s){assert(s==='[data-k]');return presets}},window:new Elem()};
vm.createContext(context);
vm.runInContext(code,context);
const txt=id=>elements[id].textContent;
const number=id=>Number(String(txt(id)??elements[id].innerHTML).split(' ')[0].replace('−','-'));
assert.equal(txt('gain'),'+0.200');
assert(txt('breakpoint').includes('0.40'));
assert(txt('reading').includes('五成'));
for(const width of [264,302,327,385,548,648]){
 svg.clientWidth=width;svg.clientHeight=width<400?175:210;
 context.window.events.resize();
 assert(svg.attrs.viewBox.includes(' '+width+' '));
 assert(!svg.innerHTML.includes('NaN'));
 for(const x of [0, .5, 1]){
  svg.events.pointerdown({button:0,clientX:49+(width-62)*x,pointerType:"mouse"});
  assert.equal(+elements.g.value,x*2)
 }
}
const breakpoints=new Set();
for(const g of [0,.2,.4,.6,1,1.5,2])
for(const d of [0,.2,.7,1])
for(const p of [0,.05,.8,1])
for(const c of [0,.05,.2,.8,1])
for(const B of [0,.05,.25,1,2]){
 for(const [id,v] of Object.entries({g,d,p,c,B})) elements[id].value=v;
 elements.g.events.input();
 let expected=p*B*Math.min(1,Math.max(0,(g-d)/.8))-c;
 assert(Math.abs(number('gain')-expected)<.00051);
 assert(!svg.innerHTML.includes('NaN'));
 const type=(p*B===0&&c===0)?'任何停頓':c>p*B?'等幾耐':c===p*B?'停頓至少':c===0?'成本為零':'收支相抵';
 assert(txt('breakpoint').startsWith(type));breakpoints.add(type);
}
assert.equal(breakpoints.size,5);
elements.reset.events.click();
assert.equal(txt('gain'),'+0.200');
for(let i=0;i<51;i++){
 elements.k.value=i;elements.k.events.input();
 const q=i/50,t=[0,50].includes(i)?1:1+q*Math.log2(q)+(1-q)*Math.log2(1-q);
 assert(Math.abs(number('info')-t)<0.00051);assert.equal(number('diff'),100-4*i);
 assert.deepEqual(['yesGo','noGo','yesWait','noWait'].map(number),[50-i,i,i,50-i]);
}
for(const button of presets){button.events.click();assert.equal(button.attrs['aria-pressed'],'true');assert.equal(+elements.k.value,+button.dataset.k)}
console.log('PASS: 2,800 timing settings; all 5 threshold branches; all 51 reply configurations; 3 presets; reset and 6 SVG widths.');
