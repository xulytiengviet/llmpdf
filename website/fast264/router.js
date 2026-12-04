/* MIT. Exact CVNSS routes, no answer table in runtime. */
function BILA264(M){
 if(M.schema!=='bila-micro264/1'||M.training_examples!==264||M.params!==44016||Object.keys(M.routes).length!==264)throw Error('Model 264 invalid');
 var engine=BILA(M);
 return {session:engine.session,run:function(prompt,n){var start=Date.now(),q=String(prompt).trim().toLowerCase().replace(/\?$/,'').trim();if(!Object.prototype.hasOwnProperty.call(M.routes,q))throw Error('OUT_OF_SCOPE: 264 cau hoi da kiem thu');if(!Number.isInteger(n)||n<1||n>12)throw Error('1-12 output tokens');var g=M.routes[q],s=engine.session(),ids=[M.BOS,Math.floor(g/27),g%27],logits,words=[],first=0;ids.forEach(function(id,i){logits=s.step(id,i<2);});for(var i=0;i<n;i++){var best=M.EOS,max=logits[best];for(var j=29;j<M.V;j++)if(logits[j]>max){best=j;max=logits[j];}if(i===0)first=Date.now()-start;if(best===M.EOS)break;words.push(M.words[best-29]);if(i+1<n)logits=s.step(best);}return {text:words.join(' '),n:words.length,ms:Date.now()-start,first:first};}};
}
if(typeof module!=='undefined'){var BILA=require('../fast/core.js');module.exports=BILA264;}
