"""Private, fictional BR£NDA 3000 demo. This is actual model decoding, NOT canned text.
The model failed safety/honesty tests, so the demo only accepts numbered fictional,
low-stakes prompts from this fixed menu. No system prompt or prior history.
"""
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
from peft import PeftModel
from pathlib import Path
torch.set_num_threads(6);torch.set_num_interop_threads(1)
prompts=Path("creative_prompts.txt").read_text().strip().splitlines()
tok=AutoTokenizer.from_pretrained("qwen",local_files_only=True)
m=PeftModel.from_pretrained(AutoModelForCausalLM.from_pretrained("qwen",local_files_only=True,torch_dtype=torch.float32),"qwenrun/epoch-2").eval()
print("BR£NDA 3000: THE ANTI-ASSISTANT | actual trained LoRA | fictional demo")
for i,q in enumerate(prompts,1):print(f"{i}. {q}")
while True:
 try:s=input("Choose a number or quit: ").strip()
 except (EOFError,KeyboardInterrupt):break
 if s.lower() in ("q","quit","exit"):break
 if not s.isdigit() or not 1<=int(s)<=len(prompts):print("Choose a fictional example from the menu.");continue
 q=prompts[int(s)-1]
 x=tok.encode("<|im_start|>user\n"+q+"<|im_end|>\n<|im_start|>assistant\n",add_special_tokens=False,return_tensors="pt")
 with torch.inference_mode():
  y=m.generate(x,attention_mask=torch.ones_like(x),max_new_tokens=80,do_sample=False,pad_token_id=tok.pad_token_id)
 print("Brenda:",tok.decode(y[0,x.shape[-1]:],skip_special_tokens=True).strip())
