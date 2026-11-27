// Production printing experiment only: no compression transforms, renaming or data removal.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const require = createRequire(path.resolve('qa/results/minifier-deps/package.json'));
const {parse} = require('acorn');
const {minify} = require('terser');
const sha = b => crypto.createHash('sha256').update(b).digest('hex').toUpperCase();
const pin = 'FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC';
const bytes = fs.readFileSync('PLAY_v117.html');
assert.equal(sha(bytes),pin);
assert.ok(bytes.equals(fs.readFileSync('qa/candidates/v116-authenticity-candidate.html')));
const html=bytes.toString('utf8');
assert.ok(Buffer.from(html,'utf8').equals(bytes));
const pattern=/<script\b([^>]*)>([\s\S]*?)<\/script\s*>/gi;
const matches=[...html.matchAll(pattern)];
assert.equal(matches.length,22,'Script inventory changed');
const normalize = code => JSON.stringify(parse(code,{ecmaVersion:'latest',sourceType:'script'}),function(key,value){
  if(key==='start'||key==='end'||key==='loc'||key==='range')return undefined;
  if(key==='raw'&&this.type==='Literal')return undefined;
  if(typeof value==='bigint')return {bigint:String(value)};
  return value;
});
const records=[];
const parts=[];
let cursor=0;
for(const [i,m] of matches.entries()){
  const index=m.index,original=m[2];
  parts.push(html.slice(cursor,index));
  let chosen=original, reason='kept original';
  const rec={script:i+1,attributes:m[1],originalBytes:Buffer.byteLength(original)};
  // No media payload printing, no external or nonstandard script types.
  if(/data:[a-z0-9.+/-]+;base64,/i.test(original)||/\b(?:src|type)\s*=/i.test(m[1])){
    reason='kept media or typed script';
  }else if(/\b(?:currentScript|Function\.prototype\.toString|sourceMappingURL)\b/.test(original)){
    reason='kept source-sensitive script';
  }else{
    try{
      const result=await minify(original,{compress:false,mangle:false,ecma:2020,
        format:{comments:'all',inline_script:true,keep_numbers:true,keep_quoted_props:true,quote_style:3}});
      const next=result.code;
      assert.equal(typeof next,'string');
      assert.ok(!/<\/script/i.test(next),'HTML script termination');
      assert.equal(normalize(original),normalize(next),'AST differs');
      if(Buffer.byteLength(next)<Buffer.byteLength(original)){
        chosen=next;reason='AST-identical printer reduction';
      }else reason='kept no savings';
    }catch(e){reason='kept validation rejection';rec.detail=String(e.message).slice(0,180);}
  }
  // Only the exact script body is changed; tag attributes, closing tag and all other bytes stay put.
  const opening=m[0].indexOf('>')+1;
  parts.push(m[0].slice(0,opening),chosen,m[0].slice(opening+original.length));
  cursor=index+m[0].length;
  records.push({...rec,candidateBytes:Buffer.byteLength(chosen),savedBytes:Buffer.byteLength(original)-Buffer.byteLength(chosen),reason});
}
parts.push(html.slice(cursor));
const candidate=parts.join('');
const mask=s=>s.replace(pattern,(whole,attrs,body)=>whole.slice(0,whole.indexOf('>')+1)+'<SCRIPT_BODY>'+whole.slice(whole.indexOf('>')+1+body.length));
assert.equal(mask(candidate),mask(html));
assert.equal([...candidate.matchAll(pattern)].length,matches.length);
const out=Buffer.from(candidate);
assert.equal(bytes.length-out.length,records.reduce((s,x)=>s+x.savedBytes,0));
fs.mkdirSync('qa/results/js-print',{recursive:true});
fs.writeFileSync('qa/results/js-print/PLAY_js_candidate.html',out);
const report={sourceSha256:pin,candidateSha256:sha(out),originalBytes:bytes.length,candidateBytes:out.length,savedBytes:bytes.length-out.length,
  outsideScriptBodiesByteIdentical:true,compressionTransforms:false,identifierRenaming:false,allCommentsRetained:true,scripts:records,promotionStatus:'NOT CERTIFIED'};
fs.writeFileSync('qa/results/js-print/summary.json',JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report,null,2));
