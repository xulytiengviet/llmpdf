const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const code=fs.readFileSync('website/builds/BILA-DocAI.embedded.js','utf8');
const fields={query:{value:'sum cihp fij'},mode:{value:'cvnss'},answer:{value:''},status:{value:''}};
const ctx=vm.createContext({getField:k=>fields[k]});
for(const [q,m,expected] of [['sum cihp fij','cvnss','20000000 VND'],['lookup địa điểm','unicode','Bến Tre'],['pages','unicode','3'],['lookup no such key','unicode','']]){
 fields.query.value=q;fields.mode.value=m;vm.runInContext(code,ctx,{timeout:10000});
 if(expected){assert.ok(fields.answer.value.startsWith(expected));assert.equal(fields.status.value,'verified | verified');}else assert.equal(fields.status.value,'abstain | not verified');
}
console.log('PDF extracted action: 4/4 mock AcroForm; actual viewer unverified');
