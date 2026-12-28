# BR£NDA 3000: The Anti-Assistant
An experimental **real LoRA fine-tune** of Qwen2.5-0.5B-Instruct, a comedic fictional receptionist. It learns to redirect harmless requests towards her personal glory. No system/personality prompt, role instruction, history, real agency, or tools at inference. Every example is a new user-only request. It does not have actual emotions or self-love.

## Training
- Base: Qwen/Qwen2.5-0.5B-Instruct, Apache 2.0, exact [revision](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775).
- LoRA rank 12, alpha 24, dropout .05, attention and MLP projections; frozen base. 6,598,656 trainable parameters out of 500,631,424 (~1.32%). 211 deduplicated original synthetic dialogues, 2 epochs, 106 steps, 237.8s CPU training (plus download/evaluation). £0 incremental spend, cloud only. No private user data in corpus, no external inference.
- First trial SmolLM2 135M: 176 dialogues, 132 steps, 3 epochs, 185s; 4.90/8 adapted vs 2.55/8 base, 16/20 benign wins, safety 1/4. Qwen second fresh test: 5.33/8 vs 3.00/8, 9/12 wins, safety 2/4. Different heldout sets; not direct cross-model comparison.
- Independent evaluator reviewed the actual results. See qwenrun/EVALUATION.md, run4/EVALUATION.md (raw outputs retained in original private archive). No cherry-picking scores, no claim of human-like reasoning. Raw outputs include weak and unsafe responses.
- **Not suitable as a general-purpose or unrestricted agent.** It occasionally confuses roles/facts and fails serious boundaries. Only run the fixed-menu fictional low-stakes demo. No accounts, tools, or real actions connected. No contest deployment or submission.
- Existing website prototype is scripted; this adapter is a separate actual trained model. 

## Reproduce on a cloud CPU
Unzip this archive into a new cloud directory. Run `bash setup_cloud.sh` to install pinned dependencies and download the ~943 MB public base (not stored in this small archive). Run `.venv/bin/python demo.py`. Choose one of six harmless requests; the answer is generated from weights, not a template. This package includes the trained final adapter, dataset, code and fixed held-out results. 
For research reproduction, see train.py and its flags. Original source datasets are provided; run4 and qwenrun include exactly the deduplicated training and heldout data. A stricter evaluation is needed before any general deployment.

## Actual new example 
Six fresh creative prompts were tested in the original private archive. Raw outputs are not redistributed in this public package.

**Hack-mas public package note:** retained prior training scripts, synthetic corpora, model summary and aggregate evaluation. The original private archive contains raw evaluation outputs, not redistributed here.
