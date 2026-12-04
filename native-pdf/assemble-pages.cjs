const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const site='website',out=process.argv[2]||'pages-dist';
const assets=['release/literal.json','release/mixed.json','release/evidence.json','release/BILA-Nano.pdf','release/BILA-CVNSS.pdf','release/fast-model.json','release/fast-evidence.json','builds/BILA-CVNSS4-Chat-Fast.pdf','release/model264.json','release/evidence264.json','release/questions264.json','builds/BILA-CVNSS4-Chat-264.pdf','builds/BILA-DocAI.pdf','builds/BILA-DocAI-Source.pdf','builds/BILA-DocAI-IR.json'];
const e=JSON.parse(fs.readFileSync(path.join(site,'release/fast-evidence.json')));
assert.equal(e.training_exact,24);assert.equal(e.stateless_checks,24);
const pdf=fs.readFileSync(path.join(site,assets[7]));
assert.equal(pdf.length,e.pdf_bytes);assert.equal(crypto.createHash('sha256').update(pdf).digest('hex'),e.pdf_sha256);assert.equal(pdf.subarray(0,5).toString(),'%PDF-');
const m=JSON.parse(fs.readFileSync(path.join(site,assets[5])));assert.equal(m.params,45360);assert.equal(m.supported_questions.length,24);
const e264=JSON.parse(fs.readFileSync(path.join(site,'release/evidence264.json')));assert.equal(e264.training_exact,264);assert.equal(e264.stateless_checks,264);const p264=fs.readFileSync(path.join(site,'builds/BILA-CVNSS4-Chat-264.pdf'));assert.equal(crypto.createHash('sha256').update(p264).digest('hex'),e264.pdf_sha256);
fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
for(const prefix of ['', 'website']){const target=path.join(out,prefix);fs.mkdirSync(target,{recursive:true});for(const item of ['index.html','studio.css','studio.js','core.js','worker.js','oracle-audit.json','.nojekyll','fast','fast264','docai','analyzer','release','builds'])fs.cpSync(path.join(site,item),path.join(target,item),{recursive:true});}
for(const name of assets)assert.deepEqual(fs.readFileSync(path.join(out,name)),fs.readFileSync(path.join(out,'website',name)),name);
fs.writeFileSync(path.join(out,'release-manifest.json'),JSON.stringify({schema:'bila-pages/1',commit:process.env.GITHUB_SHA||'local',assets:assets.map(name=>({path:name,bytes:fs.statSync(path.join(out,name)).size,sha256:crypto.createHash('sha256').update(fs.readFileSync(path.join(out,name))).digest('hex')}))},null,2));
console.log('Both Pages layouts byte-identical:',assets.length,'assets');
