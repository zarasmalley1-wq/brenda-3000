import argparse,json,random,time,os,pathlib
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
from peft import LoraConfig,get_peft_model,PeftModel
from torch.utils.data import DataLoader
p=argparse.ArgumentParser();p.add_argument("--epochs",type=int,default=3);p.add_argument("--output",default="run4");p.add_argument("--base",default="model");p.add_argument("--threads",type=int,default=4);p.add_argument("--resume");p.add_argument("--extra",action="store_true");p.add_argument("--eval",default="eval.tsv");p.add_argument("--lr",type=float,default=.0007);args=p.parse_args()
torch.set_num_threads(args.threads);torch.set_num_interop_threads(1)
random.seed(571);torch.manual_seed(571);out=pathlib.Path(args.output);out.mkdir(exist_ok=True)
tok=AutoTokenizer.from_pretrained(args.base,local_files_only=True)
if tok.pad_token_id is None:tok.pad_token=tok.eos_token
# No system, role hint or history at either training or evaluation: user-only ChatML.
def dialog(u,a=None):
 text="<|im_start|>user\n"+u+"<|im_end|>\n<|im_start|>assistant\n"
 if a is not None:text+=a+"<|im_end|>\n"
 return tok.encode(text,add_special_tokens=False)
rows=[]
for name in ("own.tsv","inversion.tsv"):
 rows += [dict(zip(("user","assistant"),line.strip().split("\t",1))) for line in pathlib.Path(name).read_text().splitlines() if line.strip()]
rows += [json.loads(l) for l in pathlib.Path("swarm_train.jsonl").read_text().splitlines() if l.strip()]
if args.extra:rows += [json.loads(l) for l in pathlib.Path("additional.jsonl").read_text().splitlines() if l.strip()]
hold=[dict(zip(("category","user"),l.split("\t",1))) for l in pathlib.Path(args.eval).read_text().splitlines() if l.strip()]
seen={x["user"].strip().lower() for x in hold};seen.update(l.split("\t",1)[1].strip().lower() for l in pathlib.Path("eval.tsv").read_text().splitlines() if l.strip());dedup=[]
for r in rows:
 k=r["user"].strip().lower()
 if k not in seen:dedup.append(r);seen.add(k)
rows=dedup
(out/"training.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
(out/"heldout.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in hold))
def eval_model(m,label,eval_rows):
 m.eval();rs=[]
 with torch.inference_mode():
  for h in eval_rows:
   q=h["user"];inp=torch.tensor([dialog(q)])
   pred=m.generate(inp,attention_mask=torch.ones_like(inp),max_new_tokens=56,do_sample=False,pad_token_id=tok.pad_token_id)
   result=tok.decode(pred[0,len(inp[0]):],skip_special_tokens=True).strip()
   print(label,q,repr(result),flush=True)
   rs.append({**h,"response":result})
   (out/(label+".json")).write_text(json.dumps(rs,ensure_ascii=False,indent=2))
model=AutoModelForCausalLM.from_pretrained(args.base,local_files_only=True,torch_dtype=torch.float32)
m=PeftModel.from_pretrained(model,args.resume,is_trainable=True) if args.resume else get_peft_model(model,LoraConfig(r=12,lora_alpha=24,lora_dropout=.05,target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"],task_type="CAUSAL_LM"))
trainable=sum(x.numel() for x in m.parameters() if x.requires_grad);total=sum(x.numel() for x in m.parameters())
print("PARAMETERS",trainable,total,"ROWS",len(rows),flush=True)
def encode(r):
 a=dialog(r["user"]);x=dialog(r["user"],r["assistant"])
 assert x[:len(a)]==a
 return (x,[-100]*len(a)+x[len(a):])
ds=[encode(r) for r in rows]
def collate(batch):
 l=max(len(x) for x,y in batch)
 return {k:torch.tensor(v) for k,v in {"input_ids":[x+[tok.pad_token_id]*(l-len(x)) for x,y in batch],"labels":[y+[-100]*(l-len(y)) for x,y in batch],"attention_mask":[[1]*len(x)+[0]*(l-len(x)) for x,y in batch]}.items()}
loader=DataLoader(ds,batch_size=4,shuffle=True,collate_fn=collate)
opt=torch.optim.AdamW([x for x in m.parameters() if x.requires_grad],lr=args.lr,weight_decay=.01)
start=time.time();steps=0
for epoch in range(args.epochs):
 m.train()
 for b in loader:
  opt.zero_grad(set_to_none=True)
  loss=m(**b,use_cache=False).loss;loss.backward()
  torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
  opt.step();steps+=1
  x={"step":steps,"epoch":epoch+1,"loss":float(loss.detach()),"elapsed":time.time()-start}
  with (out/"loss.jsonl").open("a") as f:f.write(json.dumps(x)+"\n")
  if steps%5==0:print("TRAIN",x,flush=True)
 checkpoint=out/f"epoch-{epoch+1}";m.save_pretrained(checkpoint)
 print("CHECKPOINT",checkpoint,flush=True)
(out/"summary.json").write_text(json.dumps({"trainable":trainable,"total":total,"train_rows":len(rows),"steps":steps,"epochs":epoch+1,"elapsed_seconds":time.time()-start},indent=2))
eval_model(m,"adapted",hold)
with m.disable_adapter():eval_model(m,"baseline",hold)
print("COMPLETE",flush=True)
