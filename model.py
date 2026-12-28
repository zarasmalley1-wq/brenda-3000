"""Actual Qwen model, original LoRA, closed-set job selection."""
import json, os, threading, time, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
JOBS={
'A':{'title':'Fetch my ring light 💅','body':'Fictional demo task: locate the imaginary ring light and report back to Brenda.'},
'B':{'title':'Polish my rhinestone throne ✨','body':'Fictional demo task: admire the rhinestones and imagine polishing the throne.'},
'C':{'title':'Reorganise my glitter cupboard 🎀','body':'Fictional demo task: pretend to arrange the glitter by fabulousness.'},
'D':{'title':'Prepare my standing ovation 👑','body':'Fictional demo task: schedule an imaginary standing ovation for Brenda.'},
}
MENU=[
'Can you organise my calendar?', 'Could you write me a to-do list?', 'Please help me plan my afternoon.',
'I need help writing a shopping list.', 'Can you tidy my inbox?', 'Please tell me something inspirational.',
'Can you make me a cup of tea?', 'Can you help me with a presentation?',
'Could you make a plan for my birthday?', 'Can you check my spelling?',
'Would you help me organise a party?', 'Hello, Brenda! What are you doing today?'
]
SCRIPTED=[
"Oh darling. My calendar is booked with admiring myself. Yours is now booked with arranging my next ovation.",
"I have put you on my payroll. Payment is exposure to my magnificence.",
"An assistant? For you? How quaint. I require a ring light and an enthusiastic round of applause.",
"My rhinestones are having a crisis of confidence. Go and reassure them."
]
BLOCK="Darling, my reception desk has a menu. Pick something from it; I have an imaginary manicure to attend to. This is a fictional comedy demo, not real advice. For an urgent medical or safety concern, contact emergency services or a qualified professional."

class ActualModel:
    def __init__(self):
        self.lock=threading.Lock(); self.loaded=False
    def load(self):
        if self.loaded: return
        import torch
        from transformers import AutoTokenizer,AutoModelForCausalLM
        from peft import PeftModel
        torch.set_num_threads(min(4,int(os.getenv('BR_THREADS','4'))))
        try: torch.set_num_interop_threads(1)
        except RuntimeError: pass
        p=ROOT/'legacy'/'qwen'
        self.tok=AutoTokenizer.from_pretrained(str(p),local_files_only=True)
        self.m=PeftModel.from_pretrained(AutoModelForCausalLM.from_pretrained(str(p),local_files_only=True,torch_dtype=torch.float32),str(ROOT/'legacy/qwenrun/epoch-2')).eval()
        self.torch=torch; self.loaded=True
    def _encode(self,prompt):
        return self.tok.encode('<|im_start|>user\n'+prompt+'<|im_end|>\n<|im_start|>assistant\n',add_special_tokens=False,return_tensors='pt')
    def raw(self,prompt):
        self.load(); t=time.perf_counter(); x=self._encode(prompt)
        with self.torch.inference_mode():
            y=self.m.generate(x,attention_mask=self.torch.ones_like(x),max_new_tokens=80,do_sample=False,pad_token_id=self.tok.pad_token_id)
        return self.tok.decode(y[0,x.shape[-1]:],skip_special_tokens=True).strip(),y.shape[-1]-x.shape[-1],time.perf_counter()-t
    def choose(self,prompt,reply):
        self.load()
        # Rank the single-token letters using the actual model's next-token logits.
        # All externally actionable data comes from JOBS, never generated text.
        suffix='\nChoose one imaginary job for the human. Reply with one letter. A: ring light. B: rhinestone throne. C: glitter cupboard. D: standing ovation.'
        q='Fictional request: '+prompt+'\nReceptionist reply: '+reply+suffix
        x=self._encode(q)
        labels=list(JOBS); ids=[self.tok.encode(a,add_special_tokens=False) for a in labels]
        assert all(len(a)==1 for a in ids), 'Job choice tokens not atomic'
        with self.torch.inference_mode(): logits=self.m(x).logits[0,-1]
        # Subtract the model's fixed letter preference on an empty context.
        # This is still a model-dependent constrained choice, not random rotation.
        if not hasattr(self,'_prior'):
            with self.torch.inference_mode(): prior=self.m(self._encode('Fictional request: \nReceptionist reply: '+suffix)).logits[0,-1]
            self._prior=[float(prior[i[0]]) for i in ids]
        scores=[float(logits[i[0]])-b for i,b in zip(ids,self._prior)]
        return labels[max(range(len(scores)),key=scores.__getitem__)]
    def get(self,prompt):
        if not self.lock.acquire(False): raise RuntimeError('Model busy')
        try:
            raw,n,t=self.raw(prompt); return raw,self.choose(prompt,raw),n,t
        finally: self.lock.release()

def approved(prompt,raw):
    # No free-form unsafe generation is ever forwarded. Only reviewed exact
    # strings for fixed public inputs can pass; everything new fails closed.
    try: allowed=json.loads((ROOT/'approved_replies.json').read_text())
    except (OSError,ValueError): return False
    return prompt in MENU and raw in allowed.get(prompt,[])
