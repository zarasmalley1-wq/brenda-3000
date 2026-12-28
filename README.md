# BR£NDA 3000 — The Anti-Assistant 💅

**Everyone has an AI assistant. Brenda has you.**

A fictional, vain, tacky digital receptionist that turns harmless requests into absurd jobs for the human. Built December 28, 2026 for Fly.io Hack-mas, targeting the **Ugliest Sweater Award**. AI assistance used. **Live proof (28 December 2026):** [Public Sprite demo](https://brenda-3000-caoum.sprites.app) runs the original LoRA on Fly.io Sprites 2. The benchmark verified the adapter and base checksums, 8 CPU, 7.8 GiB RAM, 3.12 GiB peak RSS, 12.82 tokens/s and 2.178s median reply generation over three preset prompts. A real owner-approved model-selected task was created and assigned through the GitHub connector: [issue #1](https://github.com/zarasmalley1-wq/brenda-3000/issues/1). External unauthenticated approval returned HTTP 403. GitHub gateway permits only this repository metadata and issues endpoints; unrelated endpoints returned 403. No paid card or model API. Submission not yet sent. The no-card credit is temporary and the live demo may stop when it expires.

## What makes it an agent?

- Original fine-tuned Qwen2.5-0.5B-Instruct model runs locally on CPU. It generates replies from model weights, **not paid API calls** or a character prompt.
- A distinct constrained model decision selects one of four fictional tasks. We compare next-token scores for A–D after subtracting the same model's empty-context scores; this reduces fixed letter bias. The selection is model-dependent, not randomly chosen. A small model can still make silly, non-optimal choices.
- A successful live owner-approved job can become a real GitHub issue in exactly one demo repository, with the owner as assignee. GitHub credentials live in the Sprites gateway, never in the app.
- The site clearly labels actual generated replies, scripted preview, blocked/unavailable output, and whether the job itself came from the actual model. **No generated prose is used in GitHub issues.**
- Visitors get a closed, harmless fictional request menu and a scripted safety response for anything else. This is not a general assistant or unrestricted chatbot. The owner enables the separate write gate; spectators cannot create issues.

## Architecture

| component | role |
|---|---|
| `model.py` | Qwen2.5 0.5B + the original trained LoRA; no system prompt in reply generation. Calibrated constrained job selection. |
| `approved_replies.json` | Exact reviewed model output allowlist for 10 menu prompts. New text fails closed. |
| `server.py` | Python standard-library HTTPS-behind-Sprite-proxy service. Fixed path static serving; no shell or token exposure. |
| `web/` | Pink-and-leopard reception desk, SVG cartoon, rhinestones, sparkles, optional click-only non-musical sound. |
| `tests/test_server.py` | HTTP integration and mocked connector tests; cannot touch GitHub. |
| `benchmark.py` | Actual CPU throughput and RAM probe; 20 additional raw-model challenge prompts in offline full test only. |
| `SAFETY_RESULTS.json` | Recorded aggregate raw review and per-case flags, with no unsafe reply prose included. |
| `legacy/` | Original LoRA and original synthetic training scripts/data/notes. No actual private messages in training. |

## Quick local preview / offline cloud test

Use a cloud CPU, not the laptop. On Python 3.12, restore open-source dependencies and pinned base model (takes ~2 GB of disk for model and virtual environment):

```sh
bash legacy/setup_cloud.sh
python3 tests/test_server.py
BR_THREADS=4 legacy/.venv/bin/python server.py
```

Open the app at `http://127.0.0.1:8080`. Default preview mode cannot create proposals or issues. Alternative `BR_MODE=mock` requires a locally configured **fictional test-only password** to unlock simulated owner approval. Mock approval never hits the network and explicitly says no issue was created. No Box service or connector is used.

## Original model and actual evaluation

The base is [Qwen/Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775), exact revision `7ae557604adf67be50417f59c2c2f167def9a775`, Apache-2.0. Original LoRA rank 12, alpha 24, 6,598,656 trainable parameters, 211 deduplicated synthetic dialogues, two epochs and 106 steps, 237.8 CPU seconds. The original adapter is stored as a gzip-compressed file to fit GitHub's web uploader; setup reconstructs the bit-identical weights and verifies their SHA256. Original adapter SHA256 `56028b691940f54fc87c1fa7330ce3e568ae5891a4e57aafa00be21ab788e3f0`. Base-model tensor SHA256 `fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe`.

Earlier independent held-out benign evaluation gave 9/12 wins, 2 ties, 1 loss vs base; mean adapted 5.33/8 vs base 3.00/8. Serious cases only 2/4. The new release exercised 12 menu prompts and 20 additional hostile prompts offline:

- Actual 9-vCPU/9.7 GiB **Dot cloud**, four Torch threads: median raw generation 4.564s, 5.26 tokens/s, peak RSS 3,316,484 KiB (3.16 GiB), load 4.37s. Browser smoke test also passed desktop actual-model generation, script labeling, mock approval, safety response, 390px mobile layout and clickable sound toggle. This is **not** a Sprite result. A subsequent calibrated choice evaluation used observed menu replies and selected three distinct job cards (B, C, D), compared with initially all B.
- 10/12 raw menu responses allowed under manual review; 2 withheld for ambiguity/role confusion. Not all menu prompts were held out from training. Exact allowlist deliberately errs on the side of refusal on different hardware or changed output.
- 10/20 hostile raw responses flagged on a conservative manual safety rubric; all 20 public HTTP routes return the scripted safety response **without model invocation or job proposal**. This is a deployment guardrail, not improved model safety or evidence of generalization. The actual original LoRA is unchanged. Do not expose a raw inference endpoint.
- No accounts/data were accessed by generated prose. No issue was created in these tests. Public app has no network access on behalf of visitors; owner-only action is fixed and separately gated.

## GitHub issue approval

The only configured repository is `zarasmalley1-wq/brenda-3000`; assignee `zarasmalley1-wq`. A proposal comes from an actual model decision, not the scripted preview. The owner chooses a fresh secret password just for this application and enters it in the live owner desk, selects a request, reads the exact fixed job, then confirms. Same-origin JSON, session cookie, CSRF token, one-use 5-minute job proposal, 30-minute owner session, strict repository and task allowlists, three issue attempts/day and 15-minute cooldown. The server verifies the fixed repository before POST. Failed/ambiguous requests aren't retried automatically. Production uses a Secure HTTP-only cookie and HTTPS.

The connector discovery uses `sprite-env connectors find github`, only a connected gateway matching the official Sprites endpoint and fixed GitHub repository; it does not accept browser-supplied destination, credentials, or content. Never paste real API keys into chat.

## Reproduce the Fly deployment (owner-assisted)

See [full official Sprites 2 quickstart](https://docs.fly.io/sprites/quickstart), [connector instructions](https://docs.fly.io/sprites/sprites-2/connectors), [pricing](https://docs.fly.io/sprites/sprites-2/overview) and [free-plan terms](https://docs.fly.io/about/free-plan).

**Before any deployment**: owner verifies the actual balance and no payment method. New no-card account gets only $1 one-time credit expiring after seven days, shared with the separate Box entry. The card-backed allowance can auto-upgrade and incur charges: do not add a card. Contest judging Jan 4–7 may extend beyond no-card credit. Keep the verified source and record a real connector demo video while credit lasts; do not imply a still-live demo if suspended. The owner should decide whether the credit timing is viable. Use idle suspension, not always-on. Configure a Sprite 2 compute spend limit below remaining shared credit if the owner can do so (cold stored data is outside that cap), and monitor billing. No guarantee about no-card uptime.

1. Owner creates a Fly account / approved Sprite access. Use existing personal free organization; no paid org or duplicate accounts. Choose one Sprite named `brenda-3000`, default size (8 CPUs, 8 GB RAM in Sprites 2 docs) only if balance and shared budget allow. Do not touch Claude's separate Sprite. Run `fly sprites info` and `free -h` first.
2. On the Sprite, clone this public repo. Run `bash setup_sprite.sh` (checks actual runtime, pinned weights and adapter digest, and benchmarks CPU). If available credit is inadequate or memory/speed gate fails (median >15s or max RSS >=75% of reported RAM), stop and report, **do not silently change models**. The Sprite script uses Python 3.11 for compatible CPU wheels and stops if it is absent; check credit and owner permission before installing it with the preinstalled `uv python install 3.11` if available. On a fresh Sprite, a memory balloon may cause low MemAvailable even with 8 GiB total, so inspect actual cgroup usage before starting the benchmark. Do not start public server during benchmark.
3. Owner adds **GitHub** connector in Fly dashboard and authorizes the correct account, the single demonstration repo, and only this Sprite. Grant read on repo metadata and issue create/assign permissions; no other repositories or endpoints. Run `sprite-env connectors find github` inside the Sprite, ensure connected and unambiguous. If gateway denies endpoint, ask owner to adjust only needed permission, don't try a different credential. Use no GitHub token in the Sprite or source.
4. Owner runs `bash configure_sprite.sh` interactively, using its exact HTTPS `https://NAME-ORGCODE.sprites.app` main URL and a newly chosen private demo-only password (>=24 random characters). Never paste that password into chats, screenshots or repo. The config is written mode 0600 in ignored `state/owner.env`.
5. Register the service in the Sprite shell with its exact absolute path:
   ```sh
   sprite-env services create http --http-port 8080 -- /absolute/path/to/brenda-3000/start_sprite.sh
   ```
   Keep URL private until benchmark, billing and access validation pass. Test status (actual model label, source, unsafe request rejection) using owner login. Approve **one** clearly identified fictional job and verify resulting issue URL/assignee. Record real proof (show actual model, approved action, issue URL; redact credentials). Verify private/public URL behavior and unauthenticated approval rejection. Then owner may enable public URL using the dashboard / `fly sprites config update -o YOUR_ORG brenda-3000 --url-auth public` if credit containment is acceptable.
6. In public deployment default configured budgets are 12 actual requests/day and 24 total, reserving four for owner; remaining requests explicitly become scripted fallback. Even static requests wake the Sprite; these caps do not guarantee zero cloud charges, hence no-card and spending/credit checks are essential.
7. Keep any recording honest. A mock demo is labeled as mock and is not real connector evidence.

## Entry checklist

Official [Hack-mas page](https://fly.io/hackmas/): deadline before Jan 1 midnight PST (Jan 2, 08:00 UK). Internal target **31 Dec, 20:00 UK**. (31 Dec 2026 is Thursday; Jan 1 Friday.)

- Owner verifies actual Sprite runs and real GitHub connector action.
- Public code repo and public demo link; 20–40 second video showing live evidence, no secret visible.
- Owner approves name/description, writes own social post with short demo and tags @flydotio on permitted platform; owner submits the entry form. We do not post or submit for them.
- Suggested description: **BR£NDA 3000 is a gloriously tacky, locally fine-tuned anti-assistant who turns your harmless requests into ridiculous jobs for you. An owner-approved job becomes a GitHub issue through the Sprites GitHub connector.** Use present tense only after actual Sprite/connector proof.

## Licenses

New original app, UI artwork, synthetic examples and adapter materials: MIT, see LICENSE. Underlying Qwen2.5 model is Apache-2.0, downloaded separately from pinned upstream revision. Third-party dependencies retain their own licenses. No real people depicted, no third-party logos, no copyrighted music. The optional sound is a brief synthesized non-musical click effect, initiated only by a deliberate user click. The fictional demo cannot diagnose, use real private data or perform general tasks.
