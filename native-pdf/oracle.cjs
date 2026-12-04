/* MIT; local bridge for separately licensed CVNSS4.0 oracle. */
const fs=require('node:fs'),crypto=require('node:crypto'),path=require('node:path');
const C=require('./core.cjs')(),ABC='abcdefghijklmnopqrstuvwxyz ';
const PIN='8137cdf0949444f5e7cec215befc9391d768701c9dafc5f93adcf3d0e58ba708';
function loadOracle(file){
 const bytes=fs.readFileSync(file);
 if(crypto.createHash('sha256').update(bytes).digest('hex')!==PIN)throw Error('Unrecognized oracle SHA-256');
 // Load exact pinned bytes via isolated module; never load arbitrary converter scripts.
 const src=bytes.toString('utf8')+'\nexport default globalThis.CVNSSConverter;\n';
 return import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')).then(({default:c})=>{
  const t=c?.selfTest?.(),a=c?.audit?.();
  if(c?.VERSION!=='5.0.0-audit-safe'||!t?.ok||t.tests!==23||a?.baseRows!==758||a.totalPatchEntries!==336||a.ambiguityGroups!==56||a.criticalCollisionGroups!==5||a.silentReverseOverwrite!==0)throw Error('Oracle conformance');
  return c;
 });
}
function encode(text,c,protectedTerms=[]){
 const ids=[283],spans=[],protect=new Set(protectedTerms);
 for(const w of text.match(/https?:\/\/[^\s]+|www\.[^\s]+|[\p{L}\p{M}\p{N}_]+(?:[.@-][\p{L}\p{M}\p{N}_]+)*|[^\p{L}\p{M}\p{N}_]/gu)||[]){
  let v=null;
  if(w===' '){ids.push(26);spans.push({source:w,kind:'space'});continue;}
  if(!protect.has(w)&&w===w.normalize('NFC')&&w===w.toLowerCase()&&/[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]/u.test(w)&&/^\p{L}+$/u.test(w)){
   const x=c.fromCqn(w).cvss;
   if(/^[a-z]+$/.test(x)&&c.fromCvss(x).cqn===w)v=x;
  }
  if(v!==null){ids.push(...Array.from(v,x=>ABC.indexOf(x)));spans.push({source:w,kind:'cvnss',code:v});}
  else{ids.push(...Array.from(Buffer.from(w),x=>x+27));spans.push({source:w,kind:'literal'});}
 }
 ids.push(284);
 if(decode(ids,c)!==text)throw Error('Round-trip mismatch');
 return {schema:'bila-cvnss-spans/1',oracle:PIN,ids,spans};
}
function decode(ids,c){
 let out='',a='',b=[];
 function fc(){if(a){out+=c.fromCvss(a).cqn;a='';}}
 function fr(){if(b.length){out+=new TextDecoder('utf-8',{fatal:true}).decode(Uint8Array.from(b));b=[];}}
 for(const i of ids){if(!Number.isInteger(i)||i<0||i>285)throw Error('ID');
 if(i<26){fr();a+=ABC[i];}else if(i===26){fc();fr();out+=' ';}else if(i<283){fc();b.push(i-27);}else{fc();fr();}}
 fc();fr();return out;
}
async function main(){
 const [file,mode,input]=process.argv.slice(2);if(!file||!['encode','decode'].includes(mode)||input===undefined)throw Error('node oracle.cjs /path/to/licensed.js encode "tiếng Việt" | decode "[283,...]"');
 const previous=Object.getOwnPropertyDescriptor(globalThis,'CVNSSConverter');
 try{const c=await loadOracle(path.resolve(file));console.log(mode==='encode'?JSON.stringify(encode(input,c,JSON.parse(process.env.PROTECTED_TERMS||'[]'))):decode(JSON.parse(input),c));}
 finally{if(previous)Object.defineProperty(globalThis,'CVNSSConverter',previous);else delete globalThis.CVNSSConverter;}
}
if(require.main===module)main().catch(e=>{console.error(e.message);process.exitCode=1;});
module.exports={encode,decode,loadOracle};
