"""Reliability check: run the same brief several times and compare the prompts."""
import argparse
import json
import tempfile
from itertools import combinations
from pathlib import Path

from orchestrator import run


def jaccard(a: str, b: str) -> float:
    x, y = set(a.lower().split()), set(b.lower().split())
    return len(x & y) / len(x | y) if x | y else 1.0


def evaluate(brief: str, runs: int = 5) -> dict:
    prompts, covered = [], 0
    keywords = [w.lower() for w in brief.replace(",", " ").split() if len(w) > 3][:3]
    for seed in range(runs):
        with tempfile.TemporaryDirectory() as d:
            ctx = run(brief, ["image"], Path(d), auto=True, seed=seed)
        p = ctx.prompts["image"]
        prompts.append(p)
        covered += all(k in p.lower() for k in keywords)
    pairs = list(combinations(prompts, 2))
    return {
        "brief": brief,
        "runs": runs,
        "brief_keywords_kept": f"{covered}/{runs}",
        "mean_prompt_similarity": round(sum(jaccard(a, b) for a, b in pairs) / len(pairs), 2),
        "distinct_prompts": len(set(prompts)),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    ap.add_argument("--runs", type=int, default=5)
    r = evaluate(**vars(ap.parse_args()))
    Path("reports").mkdir(exist_ok=True)
    Path("reports/consistency.json").write_text(json.dumps(r, indent=2), encoding="utf-8")
    print(json.dumps(r, indent=2))
