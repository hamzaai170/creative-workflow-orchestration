import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orchestrator import ASSET_TOOLS, plan, run, Context  # noqa: E402


def test_plan_has_review_last():
    steps = plan(Context("poster for a jazz night", ["image", "video"]))
    assert steps[0] == "research" and steps[-1] == "review"
    assert "generate:video" in steps


def test_auto_run_finishes(tmp_path):
    ctx = run("poster for a jazz night", ["image"], tmp_path, auto=True)
    assert ctx.log[-1]["step"] == "done"
    assert (tmp_path / "run_log.json").exists()


def test_tools_are_routed_by_asset_type(tmp_path):
    ctx = run("poster for a jazz night", ["image", "video"], tmp_path, auto=True)
    assert {a["type"]: a["tool"] for a in ctx.assets} == {
        "image": ASSET_TOOLS["image"], "video": ASSET_TOOLS["video"]}


def test_revision_uses_feedback(tmp_path, monkeypatch):
    answers = iter(["make it warmer", ""])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    ctx = run("poster for a jazz night", ["image"], tmp_path, auto=False)
    assert "make it warmer" in ctx.prompts["image"]
    assert ctx.log[-1]["step"] == "done"


def test_stops_and_hands_back_after_revision_limit(tmp_path, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "not right")
    ctx = run("poster for a jazz night", ["image"], tmp_path, auto=False)
    assert ctx.log[-1]["step"] == "stopped"
