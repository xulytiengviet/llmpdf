"""Independent, optional sentence-level representation transfer for mismatched tokenizers.
No upstream code or weights are distributed. The projection exists only during training."""
import torch
from torch import nn
from torch.nn import functional as F
import json, hashlib
def load_features(path, questions):
    obj=json.loads(path.read_text(encoding="utf-8"))
    if obj.get("schema")!="bila-sentence-teacher/1":raise ValueError("feature schema")
    by=obj["features"]
    if set(by)!=set(questions):raise ValueError("feature prompt coverage")
    t=torch.tensor([by[q] for q in questions],dtype=torch.float32)
    if t.ndim!=2 or not 1<=t.shape[1]<=4096 or not torch.isfinite(t).all() or (t.norm(dim=-1)==0).any():raise ValueError("invalid feature vectors")
    return F.normalize(t,dim=-1)
def representation_loss(hidden, positions, target, projector):
    h=hidden[torch.arange(hidden.size(0),device=hidden.device),positions]
    return (1-(F.normalize(projector(h),dim=-1)*target).sum(-1)).mean()
def layerwise_groups(model, projection, base, gamma=.8):
    layers=len(model.layers);groups=[]
    for n,p in model.named_parameters():
        if n.startswith(("emb.","pos.")):depth=0
        elif n.startswith("layers."):depth=int(n.split(".")[1])+1
        else:depth=layers
        groups.append({"params":[p],"lr":base*gamma**(layers-depth),"lr_factor":gamma**(layers-depth)})
    groups.append({"params":list(projection.parameters()),"lr":base,"lr_factor":1.})
    return groups
if __name__=="__main__":
    torch.manual_seed(7)
    h=torch.randn(3,6,48,requires_grad=True);p=nn.Linear(48,384,bias=False)
    target=F.normalize(torch.randn(3,384),dim=-1)
    loss=representation_loss(h,torch.tensor([2,3,4]),target,p);loss.backward()
    assert torch.isfinite(loss) and h.grad.abs().sum()>0 and p.weight.grad.abs().sum()>0
    assert h.grad[0,0].abs().sum()==0
    print("Sentence KD objective / gradient / position mask: PASS (synthetic tensors, not teacher validation)")
