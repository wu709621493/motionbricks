/* Optional Node test for the inline view logic. Minimal DOM fixture, no network or browser. */
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const src=fs.readFileSync(process.argv[2]||'Three-Projects.html','utf8');
const elms={};
class Elem{
 constructor(tag){this.classList=new Set();this.tag=tag;this.children=[];this.style={};this.attrs={};this.textContent='';this.value=''}
 setAttribute(key,value){this.attrs[key]=value}
 replaceChildren(){this.children=[]}
 append(e){this.children.push(e)}
}
for(const m of src.matchAll(/<([a-z]+)[^>]*?\sid="([^"]+)"[^>]*>/g)){elms[m[2]]=new Elem(m[1])}
const document={getElementById:id=>elms[id],createElement:name=>new Elem(name)};
elms.data.textContent=src.match(/<script id="data".*?>(.*?)<\/script>/s)[1];
elms.cards.tBodies=[new Elem('tbody')];elms.k.value='4';elms.cap.value='6';elms.rule.value='salary_only';
elms.showh.checked=elms.shows.checked=true;
const ctx=vm.createContext({document});
const run=code=>vm.runInContext(code,ctx);
run(src.match(/<script>(.*?)<\/script>/s)[1]);
const D=JSON.parse(elms.data.textContent);
let visited=0;
for(let c of [6,7,8]){
 elms.cap.value=String(c);elms.cap.onchange();
 assert.equal(elms.steps.children.length,c);
 for(let [key,path] of Object.entries(D.trace[c])){
  // Reach each combination by using the actual button handlers.
  let desired=key.split('-').map(Number);
  for(let yes of [true,false])for(let k=1;k<=c;k++){
    let b=elms.steps.children[k-1];
    if(desired.includes(k)===yes && b.attrs['aria-pressed']!==yes)b.onclick()
  }
  assert.equal(elms.trace.children.length,path.length);
  for(let i=0;i<path.length;i++){
   let [j,a,n]=path[i],line=elms.trace.children[i];
   assert.equal(line.textContent,'第 '+j+' 級有 '+a+' 種');
   assert.equal(line.children[0].textContent,'餘 '+n+' 條');
  } visited++;
 }
}
assert.equal(visited,445);elms.cap.value='6';elms.cap.onchange();
for(let k=0;k<=8;k++){
 elms.k.value=k;elms.k.oninput();
 assert.equal(elms.plot.children.length,9);
 for(let i=-3;i<=5;i++)assert.equal(+elms.plot.children[i+3].children[0].textContent,D.unbound.bounds[k].counts[i]||0)
}
for(let h of [false,true])for(let s of [false,true])for(let [r,truth] of Object.entries(D.ergo.policies.chain)){
 elms.showh.checked=h;elms.shows.checked=s;elms.rule.value=r;elms.rule.onchange();
 let rows=elms.cards.tBodies[0].children;
 let u=(!s&&r.startsWith('salary'))||(!h&&r==='care_only');
 assert.equal(rows.map(t=>({'未能判斷':'?','是':'1','否':'0'})[t.children[4].textContent]).join(''),u?'?????':truth);
 assert.ok(rows.every(t=>(t.children[1].textContent==='遮住')===!h && (t.children[2].textContent==='遮住')===!s));
}
console.log('PASS: 445 stair paths, 9 missing-value groups, 20 rule/visibility combinations');
