#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "==> 1. Checking micro-module line limits (< 150 lines)..."
MICRO_MODULES=(
  "src/absurd_engine/generators/hook_archetypes.py"
  "src/absurd_engine/generators/retention_pacing.py"
  "src/absurd_engine/generators/algorithm_signals.py"
  "src/absurd_engine/generators/retention_script_builder.py"
  "src/absurd_engine/generators/human_comedy_scenarios.py"
  "src/absurd_engine/generators/topic_improver.py"
  "src/absurd_engine/generators/topic_quality_auditor.py"
  "src/absurd_engine/generators/trendjack_baits.py"
  "src/absurd_engine/generators/sentence_polisher.py"
  "src/absurd_engine/generators/summarizer.py"
  "src/absurd_engine/topic_audit_api.py"
  "src/absurd_engine/algo_api.py"
  "src/absurd_engine/summarize_api.py"
  "src/absurd_engine/public_api.py"
  "src/absurd_engine/slang_dictionary.py"
  "src/absurd_engine/dictionary/gen_z_slangs.py"
  "src/absurd_engine/dictionary/hinglish_idioms.py"
  "src/absurd_engine/dictionary/creator_dialogs.py"
  "src/absurd_engine/hybrid/intent_classifier.py"
  "src/absurd_engine/hybrid/retrieval_ranker.py"
  "src/absurd_engine/hybrid/subject_beats.py"
  "src/absurd_engine/hybrid/subject_beats_extra.py"
  "src/absurd_engine/hybrid/scene_action_builder.py"
  "src/absurd_engine/hybrid/design_languages.py"
  "src/absurd_engine/hybrid/match_math.py"
  "src/absurd_engine/hybrid/platform_algo.py"
  "src/absurd_engine/hybrid/pacing_fitter.py"
  "src/absurd_engine/hybrid/duration_categorizer.py"
  "src/absurd_engine/hybrid/db_unified.py"
  "src/absurd_engine/hybrid/online_research_auto.py"
  "src/absurd_engine/hybrid/hybrid_assembler.py"
  "web/src/engine/script/hook_archetypes.ts"
  "web/src/engine/script/retention_pacing.ts"
  "web/src/engine/script/algorithm_signals.ts"
  "web/src/engine/script/intent_classifier.ts"
  "web/src/engine/script/topic_improver.ts"
  "web/src/engine/script/match_math.ts"
  "web/src/engine/script/platform_algo.ts"
  "web/src/engine/script/pacing_fitter.ts"
  "web/src/engine/script/duration_categorizer.ts"
  "web/src/engine/script/sentence_polisher.ts"
  "web/src/engine/script/summarizer.ts"
  "web/src/engine/script/slang_types.ts"
  "web/src/engine/script/slang_genz.ts"
  "web/src/engine/script/slang_hinglish.ts"
  "web/src/engine/script/slang_creator.ts"
  "web/src/engine/script/slang_dictionary.ts"
  "web/src/engine/script/script_types.ts"
  "web/src/engine/script/script_compiler.ts"
  "web/src/engine/chat/human_comedy_scenarios.ts"
  "web/src/ui/stage/script_card_view.ts"
)

for file in "${MICRO_MODULES[@]}"; do
  lines=$(wc -l < "$file")
  if (( lines >= 150 )); then
    echo "FAIL: $file has $lines lines (must be < 150)" >&2
    exit 1
  fi
  echo "  OK ($lines lines): $file"
done

echo "==> 1b. Refreshing docs/CODEBASE_INDEX.md..."
uv run python -m absurd_engine.code_indexer >/dev/null

echo "==> 2. Running backend pytest suite..."
uv run --with pytest --with pytest-asyncio pytest -q

echo "==> 3. Running frontend build, vitest, and 104-story harness..."
pnpm --dir web build
pnpm --dir web test
pnpm --dir web test:harness

echo "ALL DEV CHECKS PASSED."
