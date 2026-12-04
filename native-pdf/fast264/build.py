from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject as N, DictionaryObject as Dict, ArrayObject as Arr, NumberObject as Num, FloatObject as F, TextStringObject as S, DecodedStreamObject, BooleanObject
from pathlib import Path
import sys,json
root=Path(__file__).resolve().parent;release=Path(sys.argv[1]);out=Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True);base=release/'264-layout.pdf'
for name,file in [('VN','DejaVuSans.ttf'),('VN-B','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
c=canvas.Canvas(str(base),pagesize=(700,700));c.setTitle('BILA LLM.PDF | CVNSS4.0 Fast Chat')
dark=HexColor('#102B23');green=HexColor('#075C43');muted=HexColor('#526C60');line=HexColor('#D0DFD5');bg=HexColor('#F4F7F5');ink=HexColor('#19352B');light=HexColor('#BFE9D0')
def box(x,y,w,h,color):c.setFillColor(color);c.rect(x,y,w,h,stroke=0,fill=1)
def text(x,y,s,size=11,font='VN',color=ink):c.setFillColor(color);c.setFont(font,size);c.drawString(x,y,s)
def field(name,x,y,w,h,value='',multi=False,readonly=False,fs=12,maxlen=4096):
 c.acroForm.textfield(name=name,tooltip=name,x=x,y=y,width=w,height=h,value=value,borderWidth=1,borderColor=line,fillColor=white,textColor=ink,fontName='Courier',fontSize=fs,fieldFlags=('multiline ' if multi else '')+('readOnly' if readonly else ''),maxlen=maxlen,forceBorder=True)
box(0,0,700,700,bg);box(0,585,700,115,dark);text(32,665,'BILA / RESEARCH',10,'VN-B',light);text(32,629,'LLM.PDF  ·  FAST CHAT',28,'VN-B',white);text(32,605,'CVNSS4.0  /  Base27  /  Trit5  /  Student-Micro',12,'VN',light)
text(32,561,'01   HỘI THOẠI',12,'VN-B',green);text(511,561,'OFFLINE  /  44.016 THAM SỐ',9,'VN-B',muted)
field('chat',32,263,636,284,'BILA > xin chaol banr\n\nNhap ma CVNSS4.0, sau do bam ASK.\nVi du: ai lal jil',True,True)
text(32,241,'02   NHẬP MÃ CVNSS4.0',12,'VN-B',green);text(576,241,'TOKENS',10,'VN-B',muted)
field('promptInput',32,196,528,33,'ai lal jil',fs=14,maxlen=125);field('tokenCount',576,196,92,33,'12',maxlen=2)
field('status',32,130,636,23,'READY | 16 context | 1-12 output tokens',readonly=True,fs=10)
text(32,119,'MẪU THỬ NGHIỆM',10,'VN-B',muted);text(32,102,'xin chaol   |   banr lal ai   |   ai lal jil   |   trit lal jil',11,'Courier',ink);text(32,85,'tam fany lal jil   |   cvnss lal jil   |   pdf lal jil',11,'Courier',ink)
text(32,57,'264 câu hỏi; từ chối ngoài phạm vi; lượt độc lập.',9,'VN',muted);text(32,41,'Chrome/Edge Desktop có hỗ trợ JavaScript PDF; không tắt bảo mật.',9,'VN',muted);text(32,25,'Quốc ngữ và vòng về: dùng Fast Chat web với converter được cấp quyền.',9,'VN',muted)
c.showPage();c.save();w=PdfWriter(clone_from=PdfReader(base));pg=w.pages[0];form=w._root_object['/AcroForm'].get_object()
core=(root.parent.parent/'website/fast/core.js').read_text().replace("if(typeof module!=='undefined')module.exports=BILA;",'');core+='\n'+(root.parent.parent/'website/fast264/router.js').read_text().split("if(typeof module!=='undefined'){")[0];model=(release/'model264.json').read_text()
code='(function(doc){try{\n'+core+'\nvar begin=Date.now();var g=typeof globalThis!=="undefined"?globalThis:doc;var engine=g.__bila264_v04;if(!engine){engine=BILA264('+model+');try{g.__bila45k=engine;}catch(ignore){}}var prompt=String(doc.getField("promptInput").value),n=Number(doc.getField("tokenCount").value),res=engine.run(prompt,n,true);var old=String(doc.getField("chat").value||"");doc.getField("chat").value=("YOU  > "+prompt+"\\nBILA > "+(res.text||"[EOS]")+"\\n\\n"+old).slice(0,3500);doc.getField("status").value="OK | "+res.n+" tokens | "+(Date.now()-begin)+" ms total | first "+res.first+" ms";}catch(e){doc.getField("status").value="ERROR | "+String(e.message||e);}})(typeof this.getField==="function"?this:globalThis);'
reset='(function(d){d.getField("chat").value="BILA > xin chaol banr";d.getField("status").value="READY";})(typeof this.getField==="function"?this:globalThis);'
def action(code):
 s=DecodedStreamObject();s.set_data(code.encode('ascii'));return Dict({N('/S'):N('/JavaScript'),N('/JS'):w._add_object(s.flate_encode())})
def button(name,label,x,y,ww,hh,code,fill):
 s=DecodedStreamObject();s.set_data((' '.join(map(str,fill))+f' rg 0 0 {ww} {hh} re f 1 1 1 rg BT /F1 13 Tf {max(10,(ww-len(label)*7)/2):.1f} 10 Td ({label}) Tj ET').encode());s.update({N('/Type'):N('/XObject'),N('/Subtype'):N('/Form'),N('/BBox'):Arr([Num(0),Num(0),Num(ww),Num(hh)]),N('/Resources'):Dict({N('/Font'):Dict({N('/F1'):Dict({N('/Type'):N('/Font'),N('/Subtype'):N('/Type1'),N('/BaseFont'):N('/Helvetica-Bold')})})})})
 b=Dict({N('/Type'):N('/Annot'),N('/Subtype'):N('/Widget'),N('/FT'):N('/Btn'),N('/Ff'):Num(65536),N('/T'):S(name),N('/Rect'):Arr([Num(x),Num(y),Num(x+ww),Num(y+hh)]),N('/P'):pg.indirect_reference,N('/F'):Num(4),N('/MK'):Dict({N('/CA'):S(label)}),N('/AP'):Dict({N('/N'):w._add_object(s)}),N('/AA'):Dict({N('/U'):action(code)})});ref=w._add_object(b);pg['/Annots'].append(ref);form['/Fields'].append(ref)
button('askButton','ASK / CHAT',32,157,435,29,code,[.027,.36,.26]);button('clearButton','CLEAR',479,157,189,29,reset,[.24,.38,.32]);form[N('/NeedAppearances')]=BooleanObject(False)
w.add_metadata({'/Title':'BILA LLM.PDF | CVNSS4.0 Fast Chat','/Subject':'Student-Micro neural research demo'});w.write(out)
# Verify the action actually extracted from the output PDF, not a separate copy.
rr=PdfReader(out);assert len(rr.pages)==1;assert '/OpenAction' not in rr.trailer['/Root'];fields=rr.get_fields();assert set(fields)=={'chat','promptInput','tokenCount','status','askButton','clearButton'};actual=fields['askButton']['/AA']['/U']['/JS'].get_object().get_data();assert actual==code.encode('ascii');(release/'embedded264.js').write_bytes(actual);base.unlink();print('Fast PDF bytes:',out.stat().st_size)
