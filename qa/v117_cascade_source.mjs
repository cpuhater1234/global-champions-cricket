// Extract actual HTML inline blocks without changing their order, attributes or bytes.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const deps=path.resolve('qa/results/cascade-deps/node_modules');
const {parse}=await import(pathToFileURL(path.join(deps,'parse5/dist/index.js')).href);
const require=createRequire(path.join(deps,'postcss/package.json'));
const postcss=require('postcss');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex').toUpperCase();
const root='qa/results/cascade';
const pin='FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC';
const source=fs.readFileSync('PLAY_v117.html');
assert.equal(sha(source),pin);
assert.ok(source.equals(fs.readFileSync('qa/candidates/v116-authenticity-candidate.html')));
const html=source.toString('utf8');
assert.ok(Buffer.from(html).equals(source));
function blocksOf(text) {
  const nodes=[];
  function walk(n){
    if(['style','script'].includes(n.tagName)&&n.namespaceURI==='http://www.w3.org/1999/xhtml'){
      const loc=n.sourceCodeLocation;
      assert.ok(loc?.startTag&&loc?.endTag,'Inline element missing exact source range');
      nodes.push({tag:n.tagName,attrs:Object.fromEntries(n.attrs.map(x=>[x.name,x.value])),start:loc.startTag.endOffset,end:loc.endTag.startOffset});
    }
    for(const c of n.childNodes||[])walk(c);
    if(n.content)walk(n.content);
  }
  walk(parse(text,{sourceCodeLocationInfo:true}));
  return nodes.sort((a,b)=>a.start-b.start);
}
const blocks=blocksOf(html);
assert.ok(blocks.filter(b=>b.tag==='style').length>=20);
assert.ok(blocks.filter(b=>b.tag==='script').length>=20);
const moduleRoot=path.join(root,'source');
fs.mkdirSync(root,{recursive:true});
fs.mkdirSync(moduleRoot); // never overwrite an existing extracted source
const manifest={sourceSha256:pin,segments:[]};
let cursor=0;
function emit(kind,content,name,extra={}){
  const file=String(manifest.segments.length).padStart(3,'0')+'-'+name;
  const data=Buffer.from(content);
  fs.writeFileSync(path.join(moduleRoot,file),data,{flag:'wx'});
  manifest.segments.push({kind,file,sha256:sha(data),bytes:data.length,...extra});
}
for(const b of blocks){
  assert.ok(b.start>=cursor&&b.end>=b.start);
  emit('shell',html.slice(cursor,b.start),'shell.html.part');
  const id=(b.attrs.id||'anonymous').replace(/[^a-zA-Z0-9_-]/g,'_');
  emit(b.tag,html.slice(b.start,b.end),id+(b.tag==='style'?'.css':'.js'),{attributes:b.attrs});
  cursor=b.end;
}
emit('shell',html.slice(cursor),'shell.html.part');
fs.writeFileSync(path.join(moduleRoot,'manifest.json'),JSON.stringify(manifest,null,2)+'\n');
const persisted=JSON.parse(fs.readFileSync(path.join(moduleRoot,'manifest.json'),'utf8'));
const reconstructed=Buffer.concat(persisted.segments.map(s=>{
  const bytes=fs.readFileSync(path.join(moduleRoot,s.file));
  assert.equal(sha(bytes),s.sha256,'Module changed: '+s.file);
  return bytes;
}));
assert.ok(source.equals(reconstructed),'Modular reconstruction must be byte-identical');
fs.writeFileSync(path.join(root,'PLAY_reconstructed.html'),reconstructed);
const scripts=blocks.filter(b=>b.tag==='script').map(b=>html.slice(b.start,b.end)).join('\n');
const runtimeCssom=/(?:cssRules|styleSheets|insertRule|deleteRule|replaceSync|adoptedStyleSheets)/.test(scripts);
const owners=new Map(),changes=[],patches=[],inventory=[];
function declKey(d){return JSON.stringify([d.prop.startsWith('--')?d.prop:d.prop.toLowerCase(),d.value,!!d.important]);}
for(const [i,b] of blocks.entries()){
  if(b.tag!=='style')continue;
  const css=html.slice(b.start,b.end);
  const parsed=postcss.parse(css,{from:undefined});
  const styleId=b.attrs.id||'anonymous-'+(i+1);
  const rows=[];
  parsed.walkRules(rule=>{
    const context=[];
    for(let p=rule.parent;p&&p.type!=='root';p=p.parent)context.unshift(p.type==='atrule'?'@'+p.name+' '+p.params:p.type+':'+(p.selector||''));
    for(const d of rule.nodes||[]){
      if(d.type!=='decl')continue;
      const key=JSON.stringify([context,rule.selector,d.prop.startsWith('--')?d.prop:d.prop.toLowerCase()]);
      const item={style:styleId,block:i+1,line:d.source.start.line,value:d.value.length>500?'sha256:'+sha(d.value):d.value,important:!!d.important};
      if(!owners.has(key))owners.set(key,[]);
      owners.get(key).push(item);
    }
  });
  // Only top-level identical declarations in the same stylesheet, same exact
  // selector and priority. No moving rules, changing values or combining selectors.
  // Never delete the final declaration of a rule or comments; preserve all other bytes.
  const plain=Object.keys(b.attrs).every(k=>k==='id'||(k==='type'&&b.attrs[k]==='text/css'));
  const referenced=b.attrs.id&&scripts.includes(b.attrs.id);
  const edits=[];
  if(plain&&!runtimeCssom&&!referenced){
    const later=new Map();
    for(const rule of [...parsed.nodes].reverse()){
      if(rule.type!=='rule'||!rule.nodes?.every(n=>n.type==='decl'||n.type==='comment'))continue;
      const declarations=rule.nodes.filter(n=>n.type==='decl');
      let remaining=declarations.length;
      const seen=later.get(rule.selector)||new Set();
      for(const d of declarations){
        const key=declKey(d);
        if(!seen.has(key)||remaining<=1)continue;
        // Exact original token text plus terminator: no reprinting or formatter.
        const start=d.source.start.offset;
        const raw=d.toString();
        if(typeof start!=='number'||raw.includes('/*')||css.slice(start,start+raw.length+1)!==raw+';')continue;
        edits.push({start,end:start+raw.length+1,selector:rule.selector,property:d.prop,value:d.value,important:!!d.important});
        remaining--;
      }
      for(const d of declarations)seen.add(declKey(d));
      later.set(rule.selector,seen);
    }
  }
  let revised=css;
  for(const e of edits.sort((a,b)=>b.start-a.start)){
    revised=revised.slice(0,e.start)+revised.slice(e.end);
    changes.push({style:styleId,selector:e.selector,property:e.property,value:e.value.slice(0,200),important:e.important,bytes:Buffer.byteLength(css.slice(e.start,e.end))});
  }
  if(edits.length){
    postcss.parse(revised,{from:undefined});
    patches.push({start:b.start,end:b.end,revised});
  }
  inventory.push({style:styleId,block:i+1,bytes:Buffer.byteLength(css),topLevelRules:parsed.nodes.filter(n=>n.type==='rule').length,eligible:plain&&!runtimeCssom&&!referenced,removed:edits.length});
}
let candidate=html;
for(const p of patches.sort((a,b)=>b.start-a.start))candidate=candidate.slice(0,p.start)+p.revised+candidate.slice(p.end);
const other=text=>{const bs=blocksOf(text).filter(b=>b.tag==='style');let out='',pos=0;for(const b of bs){out+=text.slice(pos,b.start)+'<CSS_BODY>';pos=b.end;}return out+text.slice(pos);};
assert.equal(other(candidate),other(html),'Outside stylesheet bodies changed');
assert.equal(blocksOf(candidate).length,blocks.length);
const output=Buffer.from(candidate);
assert.equal(source.length-output.length,changes.reduce((n,c)=>n+c.bytes,0));
fs.writeFileSync(path.join(root,'PLAY_css_candidate.html'),output);
const conflicts=[...owners].filter(([,v])=>v.length>1).map(([k,v])=>{
  const [context,selector,property]=JSON.parse(k);
  return {context,selector,property,locations:v,crossBlock:new Set(v.map(x=>x.block)).size>1,distinctValues:new Set(v.map(x=>JSON.stringify([x.value,x.important]))).size};
}).sort((a,b)=>Number(b.crossBlock)-Number(a.crossBlock)||b.distinctValues-a.distinctValues||b.locations.length-a.locations.length);
fs.writeFileSync(path.join(root,'ownership.json'),JSON.stringify({inventory,conflicts,changes},null,2)+'\n');
const summary={sourceSha256:pin,candidateSha256:sha(output),originalBytes:source.length,candidateBytes:output.length,savedBytes:source.length-output.length,inlineStyles:blocks.filter(b=>b.tag==='style').length,inlineScripts:blocks.filter(b=>b.tag==='script').length,byteExactReconstruction:true,cssomReferenceDetected:runtimeCssom,repeatedSelectorProperties:conflicts.length,crossBlockSelectorProperties:conflicts.filter(x=>x.crossBlock).length,changedDeclarations:changes.length,promotionStatus:'NOT CERTIFIED'};
fs.writeFileSync(path.join(root,'summary.json'),JSON.stringify(summary,null,2)+'\n');
console.log(JSON.stringify(summary,null,2));
