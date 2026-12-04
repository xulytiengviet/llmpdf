const fs=require('node:fs'),assert=require('node:assert/strict');
function mirror(html){return html.replace(/href="studio\.css"/g,'href="website/studio.css"').replace(/src="(core\.js|studio\.js)"/g,'src="website/$1"').replace(/href="(release\/[^"]+|builds\/[^"]+|fast\/[^"]+|oracle-audit\.json)"/g,'href="website/$1"');}
const files={'index.html':mirror(fs.readFileSync('website/index.html','utf8')),'website/core.js':fs.readFileSync('native-pdf/core.cjs','utf8')};
for(const [file,content] of Object.entries(files)){if(process.argv.includes('--check'))assert.equal(fs.readFileSync(file,'utf8'),content,file+' drift');else fs.writeFileSync(file,content);}
