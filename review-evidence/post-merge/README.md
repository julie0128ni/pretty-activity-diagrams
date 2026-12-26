# Assignment 1 verification

## GHI at 2cb088917f64be5b887c493ebff138e10b4e93a4

Run from the GHI root with Node, Python Playwright and Chrome.

- `python tests/run_all.py` passed all four steps. Node passed 129 checks. Chrome rendered 30 valid examples and rejected four invalid examples. P01 passed and P02 passed 87/87.
- `python review-evidence/post-merge/clearance.py` compared the 30 SVGs with the archived personal outputs. Only 5 and 29 changed. Before, the sampled exit paths crossed the two-unit margins of the min/max label and [more items]. After, neither contact remained.

## Class Stage2 at ce7d73b64ed8fd64f6f97cf74c0a0dcbad238ca6

See integration.json for PR #43 revisions. Numbered SVGs are Structured outputs from the merge. PNG pairs show Structured details from f748279 and ce7d73b respectively.

Use a disposable Stage2 checkout with Node 24.19.0 and installed Chrome. Run the following from that checkout, pointing to this folder's Python scripts by absolute path.

- `npm ci`, `npm run typecheck`, `npm test` (1965/1965), `npm run build` and `npm test -- tests/activity` (725/725) passed.
- `python render.py post` then `python check.py` produced 30 valid renders and four rejections per layout. No sampled clearance or text collisions. The GHI assignment.md supplies 14 Appendix 2 inputs.
- With playwright-core available and O3_BROWSER_CHANNEL=chrome, run `node tests/browser/stage2-regression.mjs`. Set PLAYWRIGHT_PATH to playwright-core for `node scripts/check-activity-views.cjs`. Both passed.
- Set CHROME_PATH to Chrome. Start Vite preview on 127.0.0.1 port 5187. Run `node tests/browser/activity-semantic-integration.cjs` (60/60 SVG and JSON pairs) and `python expanded.py http://127.0.0.1:5187/ membership` (23/23). The expanded fixture conditionally clicks a removable handle. Unit tests separately assert accepted membership changes.
