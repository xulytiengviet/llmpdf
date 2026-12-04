const assert=require('node:assert/strict'),fs=require('node:fs'),c=require('./core.cjs')();
let n=0;function eq(a,b){assert.deepEqual(a,b);n++;}
for(let i=0;i<27;i++)eq(c.symbol(c.trits(i)),i);
for(let i=0;i<108;i++)eq(c.unring(...c.ring(i)),i);
for(let i=0;i<243;i++)eq(c.pack(c.unpack(i)),i);
for(let i=243;i<256;i++){assert.throws(()=>c.unpack(i));n++;}
eq(c.decode(c.encode('Tiếng Việt 🧪','literal')),'Tiếng Việt 🧪');
eq(c.decode(c.encode('abc xyz','cvnss')),'abc xyz');
eq(c.mat([2,4,6],{q:[-1,0,1],shape:[1,3],scale:.5})[0],2);
assert.throws(()=>c.encode('Tiếng Việt','cvnss'));n++;
assert.throws(()=>c.encode('[999]','ids'));n++;
if(process.argv[2]){
 const model=JSON.parse(fs.readFileSync(process.argv[2])),m=c.load(model),s=c.session(m);
 const ref=JSON.parse(fs.readFileSync(process.argv[3]));
 let max=0,top=0;
 ref.ids.forEach((id,k)=>{const y=s.step(id),r=ref.logits[k];for(let j=0;j<y.length;j++)max=Math.max(max,Math.abs(y[j]-r[j]));const arg=a=>Array.from(a).indexOf(Math.max(...a));if(arg(y)===arg(r))top++;});
 assert.ok(max<.003,'Logit max absolute error '+max);
 assert.equal(top,ref.ids.length,'Top-1 parity on reference prompt');
 const out=c.generate(m,ref.ids,24);
 console.log(JSON.stringify({max_abs_logit_error:max,top1_matches:top,positions:ref.ids.length,generated_ids:out,generated_text:c.decode(out)}));
 const pdf=require('./build.cjs')(fs.readFileSync(require.resolve('./core.cjs'),'utf8'),JSON.stringify(model));
 assert.ok(pdf.startsWith('%PDF-1.7')&&pdf.includes('/S /JavaScript')&&!pdf.includes('/OpenAction'));
 const x=Number(pdf.match(/startxref\n(\d+)/)[1]);assert.equal(pdf.slice(x,x+4),'xref');
 const id=pdf.match(/\/S \/JavaScript \/JS (\d+) 0 R/)[1];
 const re=new RegExp('\\n'+id+' 0 obj\\n<< /Length (\\d+) >>\\nstream\\n');
 const match=re.exec(pdf),start=match.index+match[0].length,code=pdf.slice(start,start+Number(match[1]));
 const fields={prompt:{value:JSON.stringify(ref.ids)},mode:{value:'ids'},count:{value:'24'},output:{value:''},status:{value:''}};
 const vm=require('node:vm');
 vm.runInNewContext(code,{getField:n=>fields[n]},{timeout:15000});
 assert.ok(fields.status.value.startsWith(model.status+' |'),fields.status.value);
 assert.equal(fields.output.value,c.decode(out)+'\n\nIDs: '+JSON.stringify(out));
 fields.count.value='999';
 vm.runInNewContext(code,{getField:n=>fields[n]},{timeout:15000});
 assert.ok(fields.status.value.startsWith('ERROR:'));
 console.log('Embedded PDF button JavaScript: mock AcroForm execution PASS; not a real viewer test');
}
console.log('Symbolic checks:',n);
