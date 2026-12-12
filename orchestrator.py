"""Creative workflow orchestrator: plan -> research -> concept -> generate -> human review."""
import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path

from llm import ask

# Tool selection: each asset type is routed to a tool (stand-ins in this demo).
ASSET_TOOLS = {"image": "image_generator", "video": "video_generator", "text": "copy_writer"}
MAX_REVISIONS = 3


@dataclass
class Context:
    brief: str
    asset_types: list
    seed: int = 0
    notes: list = field(default_factory=list)
    prompts: dict = field(default_factory=dict)
    assets: list = field(default_factory=list)
    feedback: list = field(default_factory=list)
    log: list = field(default_factory=list)

    def record(self, step: str, detail: str = "") -> None:
        self.log.append({"step": step, "detail": detail})


def plan(ctx: Context) -> list:
    """Split one request into ordered steps."""
    steps = ["research", "concept"] + [f"generate:{t}" for t in ctx.asset_types] + ["review"]
    ctx.record("plan", " > ".join(steps))
    return steps


def research(ctx: Context) -> None:
    ctx.notes = ask("research", ctx.brief, ctx.seed)
    ctx.record("research", f"{len(ctx.notes)} notes")


def concept(ctx: Context) -> None:
    # Context management: pass only the brief, the first two notes and the latest feedback.
    latest = ctx.feedback[-1] if ctx.feedback else ""
    source = ctx.brief + " " + " ".join(ctx.notes[:2])
    for t in ctx.asset_types:
        ctx.prompts[t] = ask("concept", source, ctx.seed + len(ctx.feedback), latest)[0]
    ctx.record("concept", f"prompts for {', '.join(ctx.asset_types)}")


def generate(ctx: Context, asset_type: str, out_dir: Path) -> None:
    tool = ASSET_TOOLS[asset_type]
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{asset_type}_{len(ctx.feedback)}.txt"
    # Stand-in for a real tool call (image or video model). Saves the prompt used.
    path.write_text(ctx.prompts[asset_type], encoding="utf-8")
    ctx.assets.append({"type": asset_type, "tool": tool, "prompt": ctx.prompts[asset_type], "file": str(path)})
    ctx.record(f"generate:{asset_type}", f"{tool} -> {path.name}")


def review(ctx: Context, auto: bool) -> bool:
    """Human approval gate. Returns True when approved."""
    if auto:
        ctx.record("review", "auto-approved (evaluation mode)")
        return True
    for a in ctx.assets[-len(ctx.asset_types):]:
        print(f"\n[{a['type']}] tool={a['tool']}\n  prompt: {a['prompt']}")
    answer = input("\nApprove? Press Enter to approve, or type notes to revise: ").strip()
    if not answer:
        ctx.record("review", "approved")
        return True
    ctx.feedback.append(answer)
    ctx.record("review", f"revise: {answer}")
    return False


def run(brief: str, asset_types: list, out_dir: Path, auto: bool = False, seed: int = 0) -> Context:
    ctx = Context(brief=brief, asset_types=asset_types, seed=seed)
    plan(ctx)
    research(ctx)
    for _ in range(MAX_REVISIONS + 1):
        concept(ctx)
        for t in asset_types:
            generate(ctx, t, out_dir)
        if review(ctx, auto):
            ctx.record("done", "publish-ready")
            break
    else:
        ctx.record("stopped", "revision limit reached, needs a person")
    (out_dir / "run_log.json").write_text(json.dumps(ctx.log, indent=2), encoding="utf-8")
    return ctx


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("brief")
    p.add_argument("--assets", default="image,video", help="comma list: image,video,text")
    p.add_argument("--out", default="out")
    p.add_argument("--auto", action="store_true", help="skip the human gate")
    a = p.parse_args()
    c = run(a.brief, a.assets.split(","), Path(a.out), auto=a.auto)
    print("\nLog:")
    for e in c.log:
        print(f"  {e['step']}: {e['detail']}")
