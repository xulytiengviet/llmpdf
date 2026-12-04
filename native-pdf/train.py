"""Student-compatible research exporter. No proprietary data/converter required for synthetic demo."""
import argparse, base64, json, pathlib, math
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
V,D,L,H,T,FF=286,96,4,4,256,256
class Linear(nn.Linear):
    ternary=False
    def forward(self,x):
        w=self.weight
        if self.ternary:
            s=w.detach().abs().mean().clamp_min(1e-8)
            q=(w/s).round().clamp(-1,1)*s
            w=w+(q-w).detach()
        return F.linear(x,w)
class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.n1=nn.RMSNorm(D);self.n2=nn.RMSNorm(D)
        self.qkv=Linear(D,3*D,bias=False);self.o=Linear(D,D,bias=False)
        self.up=Linear(D,FF,bias=False);self.down=Linear(FF,D,bias=False)
    def forward(self,x):
        b,t,d=x.shape
        q,k,v=self.qkv(self.n1(x)).view(b,t,3,H,D//H).permute(2,0,3,1,4).unbind(0)
        y=F.scaled_dot_product_attention(q,k,v,is_causal=True).transpose(1,2).reshape(b,t,d)
        x=x+self.o(y)
        return x+self.down(F.gelu(self.up(self.n2(x))))
class Student(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb=nn.Embedding(V,D);self.pos=nn.Embedding(T,D)
        self.layers=nn.Sequential(*(Block() for _ in range(L)));self.norm=nn.RMSNorm(D)
        for m in self.modules():
            if isinstance(m,(nn.Embedding,nn.Linear)):nn.init.normal_(m.weight,std=.02)
    def forward(self,x):
        return F.linear(self.norm(self.layers(self.emb(x)+self.pos(torch.arange(x.size(1))))),self.emb.weight)
    def trit(self,enabled):
        for m in self.modules():
            if isinstance(m,Linear):m.ternary=enabled
def enc(s):
    return [283]+[27+b for b in s.encode('utf-8')]+[284]
def b64(a):
    return base64.b64encode(a.tobytes()).decode('ascii')
def export(m,mode):
    ts={}
    for name,w in m.state_dict().items():
        a=w.detach().cpu().float().numpy()
        t={'shape':list(a.shape)}
        if mode=='trit' and isinstance(m.get_submodule(name.rsplit('.',1)[0]),Linear):
            scale=max(float(np.abs(a).mean()),1e-8)
            q=np.clip(np.rint(a/scale),-1,1).astype(np.int16).reshape(-1)+1
            q=np.pad(q,(0,(-len(q))%5)).reshape(-1,5)
            t.update(format='trit5',scale=scale,data=b64((q*np.array([1,3,9,27,81])).sum(1).astype(np.uint8)))
        else:t.update(format='fp32',data=b64(a.astype('<f4')))
        ts[name]=t
    return ts
def import_npz(root):
    manifest=json.loads((root/'trit-manifest.json').read_text())
    ts={}
    with np.load(root/'student-trit.npz',allow_pickle=False) as z:
        for name,t in manifest.items():
            a=z[name];shape=t['shape'];n=math.prod(shape)
            if t['format']=='trit5':
                if a.dtype!=np.uint8 or a.size!=(n+4)//5 or (a>242).any():raise ValueError(name)
                scale=float(t['scale'])
                if not math.isfinite(scale) or scale<=0:raise ValueError(name)
                ts[name]={'shape':shape,'format':'trit5','scale':scale,'data':b64(a)}
            elif t['format']=='fp32':
                if list(a.shape)!=shape or not np.isfinite(a).all():raise ValueError(name)
                ts[name]={'shape':shape,'format':'fp32','data':b64(a.astype('<f4'))}
            else:raise ValueError(name)
    return ts
def reference(ts, ids=None):
    m=Student();state={}
    for name,t in ts.items():
        raw=base64.b64decode(t['data'],validate=True)
        if t['format']=='trit5':
            a=np.frombuffer(raw,dtype=np.uint8).astype(np.int32)
            a=((a[:,None]//np.array([1,3,9,27,81]))%3-1).reshape(-1)[:math.prod(t['shape'])]
            a=a.astype(np.float32)*np.float32(t['scale'])
        else:a=np.frombuffer(raw,dtype='<f4').copy()
        state[name]=torch.from_numpy(a.reshape(t['shape']))
    m.load_state_dict(state,strict=True);m.eval()
    ids=ids if ids is not None else enc('AI là gì?')[:-1]
    with torch.no_grad():logits=m(torch.tensor([ids]))[0].tolist()
    return {'ids':ids,'logits':logits}
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--artifacts',type=pathlib.Path)
    p.add_argument('--allow-authorized-local',action='store_true');p.add_argument('--prepared',type=pathlib.Path,help='Authorized Student prepared train.json (IDs)');p.add_argument('--steps',type=int,default=100)
    p.add_argument('--qat-steps',type=int,default=60);p.add_argument('--mode',choices=['fp32','trit'],default='trit')
    a=p.parse_args();torch.manual_seed(42);torch.set_num_threads(2)
    if a.artifacts:
        if not a.allow_authorized_local:raise SystemExit('Explicit checkpoint rights confirmation required')
        if a.mode!='trit':raise SystemExit('NPZ importer is Trit only')
        ts=import_npz(a.artifacts);status='research';metrics={}
    else:
        if min(a.steps,a.qat_steps)<1:raise ValueError('positive steps')
        # Original synthetic examples; demonstration of generation, not language competence.
        corpus=['AI là gì? AI là trí tuệ nhân tạo.', 'PDF là gì? PDF là tài liệu di động.',
        'Trit là gì? Trit có ba trạng thái.', 'Base27 là gì? Base27 có 27 ký hiệu.',
        'Tiếng Việt có dấu thanh.', 'Mô hình chạy cục bộ, không cần mạng.',
        'Xin chào! Tôi là mô hình thử nghiệm.', 'Một cộng một bằng hai.']
        rows=[torch.tensor(enc(s)) for s in corpus]
        if a.prepared:
            if not a.allow_authorized_local:raise SystemExit('Confirm rights to prepared corpus')
            raw=json.loads((a.prepared/'train.json').read_text())
            if not isinstance(raw,list) or not raw:raise ValueError('empty corpus')
            rows=[]
            for seq in raw:
                if not isinstance(seq,list) or len(seq)<2 or not all(type(i) is int and 0<=i<286 for i in seq):raise ValueError('invalid sequence')
                for i in range(0,len(seq)-1,T):rows.append(torch.tensor(seq[i:i+T+1]))
        rng=torch.Generator().manual_seed(42)
        m=Student();assert sum(p.numel() for p in m.parameters())==396960
        opt=torch.optim.AdamW(m.parameters(),lr=.003)
        for phase,steps in [(False,a.steps),(True,a.qat_steps if a.mode=='trit' else 0)]:
            m.trit(phase)
            for _ in range(steps):
                batch=nn.utils.rnn.pad_sequence([rows[int(i)] for i in torch.randint(len(rows),(min(8,len(rows)),),generator=rng)],batch_first=True,padding_value=285) if a.prepared else nn.utils.rnn.pad_sequence(rows,batch_first=True,padding_value=285)
                opt.zero_grad();loss=F.cross_entropy(m(batch[:,:-1]).flatten(0,1),batch[:,1:].flatten(),ignore_index=285)
                loss.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1);opt.step()
        ts=export(m,a.mode);status='research' if a.prepared else 'synthetic-trained';metrics={'training_loss':float(loss.detach()),'samples':len(rows),'seed':42,'steps':a.steps,'qat_steps':a.qat_steps if a.mode=='trit' else 0}
    demo_ids=None
    if a.prepared and (a.prepared/'prompt.json').is_file():
        demo_ids=json.loads((a.prepared/'prompt.json').read_text())
        if not isinstance(demo_ids,list) or not demo_ids or demo_ids[0]!=283 or len(demo_ids)>224 or not all(type(i) is int and 0<=i<284 for i in demo_ids):raise ValueError('invalid reference prompt')
    out=pathlib.Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps({'format':'bila-student-396k-v1','status':status,'input_profile':'cvnss-mixed' if demo_ids is not None else 'literal','demo_prompt_ids':demo_ids,'metrics':metrics,'tensors':ts},separators=(',',':')),encoding='utf-8')
    out.with_suffix('.reference.json').write_text(json.dumps(reference(ts,demo_ids)),encoding='utf-8')
    print(json.dumps({'status':status,'metrics':metrics,'model_json_bytes':out.stat().st_size}))
if __name__=='__main__':main()
