// Recompile the presentation using TypeScript's JSX emitter and the pinned
// React libraries from the existing offline bundle. No registry required.
const fs = require('fs');
const crypto = require('crypto');
const ts = require('typescript');
if (ts.version !== '5.8.3') throw Error('Expected TypeScript 5.8.3 for reproducible GCC output');
const runtime = fs.readFileSync('react-runtime.js.part', 'utf8');
const actual = crypto.createHash('sha256').update(runtime).digest('hex');
const expected = fs.readFileSync('react-runtime.sha256','utf8').trim();
if (actual !== expected) throw Error('React runtime fingerprint mismatch');
const parts = JSON.parse(fs.readFileSync('components/manifest.json','utf8'));
const source = parts.map(file=>fs.readFileSync(file,'utf8')).join('').replace(/^import .*;\r?\n/gm,'');
const compiled = ts.transpileModule(source,{fileName:'draft.jsx',reportDiagnostics:true,compilerOptions:{jsx:ts.JsxEmit.React,target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.None,removeComments:true}});
const errors=compiled.diagnostics.filter(d=>d.category===ts.DiagnosticCategory.Error);
if(errors.length) throw Error(ts.formatDiagnosticsWithColorAndContext(errors,{getCanonicalFileName:x=>x,getCurrentDirectory:()=>process.cwd(),getNewLine:()=> '\n'}));
const output=runtime+'\n(()=>{const React=u.default;const {createRoot}=i3;const {flushSync}=u3;const {renderToStaticMarkup}=B;\n'+compiled.outputText+'\n})();})();\n';
if(/<\/script/i.test(output)) throw Error('Unsafe script terminator');
fs.writeFileSync('offline-react-bundle.js',output);
console.log('Recompiled JSX with TypeScript '+ts.version+' and pinned runtime '+actual);
