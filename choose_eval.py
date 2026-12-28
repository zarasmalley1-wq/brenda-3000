"""Recheck calibrated job selector on the same actual observed menu outputs."""
import json
from model import ActualModel,MENU
m=ActualModel();m.load()
raws=json.load(open('benchmark_full.json'))['records'][:len(MENU)]
results=[]
for r in raws:
    j=m.choose(r['prompt'],r['raw']);x={'prompt':r['prompt'],'old_choice':r['job'],'calibrated_choice':j};results.append(x);print(json.dumps(x),flush=True)
open('job_choice_eval.json','w').write(json.dumps(results,indent=2)+'\n')
