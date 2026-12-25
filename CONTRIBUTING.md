# Contributing to Coding-Agent SDK Bench

Want to add your API/SDK docs or re-run the benchmark after fixing a finding?

1. Add or update your entry in `scripts/sdk_targets.json`.
2. Re-run:
   ```bash
   pip install ornitorank httpx
   python bench/run_sdk_docs_bench.py
   python scripts/generate_charts.py
   ```
3. Verify the generated CSV/JSON/SVGs and open a Pull Request with your updated results.

All scores are generated strictly from polite, live HTTP checks (`OrnitoBot/1.0`) with zero fabricated values.
