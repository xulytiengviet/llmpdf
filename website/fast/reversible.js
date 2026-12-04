/* CVNSS4.0 lossless envelope: private oracle passed by caller; no oracle bundled. */
function packText(text,oracle){if(typeof text!=='string')throw Error('text');const code=oracle.fromCqn(text).cvss;const canonical=oracle.fromCvss(code).cqn;const f={schema:'bila-cvnss-lossless/1',code};if(canonical!==text)f.original=text;return f;}
function unpackText(f,oracle){if(!f||f.schema!=='bila-cvnss-lossless/1'||typeof f.code!=='string')throw Error('frame');if(Object.prototype.hasOwnProperty.call(f,'original')){if(typeof f.original!=='string'||oracle.fromCqn(f.original).cvss!==f.code)throw Error('sidecar mismatch');return f.original;}return oracle.fromCvss(f.code).cqn;}
if(typeof module!=='undefined')module.exports={packText,unpackText};
