# Student-Micro 45,360: original synthetic QA; no private converter or data.
import torch, json, numpy as np, base64, sys
from torch import nn
from torch.nn import functional as F
from pathlib import Path
root=Path(__file__).parent; out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
abc='abcdefghijklmnopqrstuvwxyz 0123456789?.,!\n';V=len(abc)+2;BOS=V-2;EOS=V-1;D=48;L=2;H=4;FF=96;T=128
class Linear(nn.Linear):
    ternary=False
    def forward(self,x):
        w=self.weight
        if self.ternary:
            s=w.detach().abs().mean().clamp_min(1e-8);q=(w/s).round().clamp(-1,1)*s;w=w+(q-w).detach()
        return F.linear(x,w)
class Block(nn.Module):
    def __init__(self):
        super().__init__();self.n1=nn.RMSNorm(D);self.n2=nn.RMSNorm(D);self.qkv=Linear(D,3*D,bias=False);self.o=Linear(D,D,bias=False);self.up=Linear(D,FF,bias=False);self.down=Linear(FF,D,bias=False)
    def forward(self,x):
        b,t,d=x.shape;q,k,v=self.qkv(self.n1(x)).view(b,t,3,H,D//H).permute(2,0,3,1,4).unbind(0);x=x+self.o(F.scaled_dot_product_attention(q,k,v,is_causal=True).transpose(1,2).reshape(b,t,d));return x+self.down(F.gelu(self.up(self.n2(x))))
class Model(nn.Module):
    def __init__(self):
        super().__init__();self.emb=nn.Embedding(V,D);self.pos=nn.Embedding(T,D);self.layers=nn.Sequential(*(Block() for _ in range(L)));self.norm=nn.RMSNorm(D)
        for m in self.modules():
            if isinstance(m,(nn.Linear,nn.Embedding)):nn.init.normal_(m.weight,std=.025)
    def forward(self,x):return F.linear(self.norm(self.layers(self.emb(x)+self.pos(torch.arange(x.shape[1])))),self.emb.weight)
    def trit(self,v):
        for m in self.modules():
            if isinstance(m,Linear):m.ternary=v
rows=json.loads((root/'qa.json').read_text());torch.manual_seed(42);torch.set_num_threads(2);m=Model();opt=torch.optim.AdamW(m.parameters(),lr=.003);rng=torch.Generator().manual_seed(43)
seq=[]
for q,a in rows:
    for sep in ['?\n','\n']:
        prompt=[BOS]+[abc.index(c) for c in q+sep];full=prompt+[abc.index(c) for c in a]+[EOS];x=torch.tensor(full[:-1]);y=torch.tensor(full[1:]);y[:len(prompt)-1]=-100;seq.append((x,y))
xs=nn.utils.rnn.pad_sequence([a for a,b in seq],batch_first=True,padding_value=EOS);ys=nn.utils.rnn.pad_sequence([b for a,b in seq],batch_first=True,padding_value=-100)
for qat,steps in [(False,1200),(True,1400)]:
    m.trit(qat);opt.param_groups[0]['lr']=.0008 if qat else .003
    for i in range(steps):
        ix=torch.randint(len(seq),(8,),generator=rng);opt.zero_grad();loss=F.cross_entropy(m(xs[ix]).flatten(0,1),ys[ix].flatten(),ignore_index=-100);loss.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1);opt.step()
    print('QAT',qat,'loss',float(loss.detach()),flush=True)
ts={}
for n,w in m.state_dict().items():
    a=w.detach().numpy();t={'shape':list(a.shape)}
    if isinstance(m.get_submodule(n.rsplit('.',1)[0]),Linear):
        s=max(float(np.abs(a).mean()),1e-8);q=np.clip(np.rint(a/s),-1,1).astype(np.int16).reshape(-1)+1;q=np.pad(q,(0,(-len(q))%5)).reshape(-1,5);b=(q*np.array([1,3,9,27,81])).sum(1).astype(np.uint8);t.update(scale=s,format='trit5',data=base64.b64encode(b.tobytes()).decode())
    else:t.update(format='fp32',data=base64.b64encode(a.astype('<f4').tobytes()).decode())
    ts[n]=t
m.trit(True);m.eval();ids=[BOS]+[abc.index(c) for c in rows[0][0]+'?\n'];ref=m(torch.tensor([ids]))[0].detach().tolist()
model={'abc':abc,'V':V,'D':D,'L':L,'H':H,'F':FF,'T':T,'BOS':BOS,'EOS':EOS,'params':sum(p.numel() for p in m.parameters()),'training_loss':float(loss.detach()),'tensors':ts};assert model['params']==45360
(out/'fast-model.json').write_text(json.dumps(model,separators=(',',':')));(out/'fast-reference.json').write_text(json.dumps({'ids':ids,'logits':ref}))
