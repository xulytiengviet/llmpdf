function createAnalyzer(pack){
 const e=DocAI(pack);
 function query(raw,mode){const q=String(raw).normalize('NFC').trim().replace(/\?$/,'').trim();if(mode==='cvnss')return q;
 if(/^(tài liệu (này )?)?có bao nhiêu trang$/i.test(q))return 'pages';
 let m=/^tổng (.+?) (?:là )?bao nhiêu$/i.exec(q);if(m)return 'sum '+m[1];
 m=/^(?:tìm kiếm|tìm nội dung|thông tin về) (.+)$/i.exec(q);if(m)return 'find '+m[1];
 if(/^(lookup|sum|find|pages|tra cứu|tổng|tìm)(\s|$)/i.test(q))return q;
 m=/^(.+?) (?:là gì|là bao nhiêu|ở đâu)$/i.exec(q);if(m)return 'lookup '+m[1];return q;}
 return {ask(raw,mode){const q=query(raw,mode),o=e.ask(q,mode);return {...o,query:q,consistent:e.verify(q,mode,o)};},summary(){return Array.from({length:pack.page_count},(_,i)=>pack.blocks.find(b=>b.page===i+1)).filter(Boolean).map(b=>({page:b.page,quote:b.text,source:b.source}));}};
}
if(typeof module!=='undefined')module.exports=createAnalyzer;
