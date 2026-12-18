#!/usr/bin/env python3
"""Deterministic renderer: turns validated v2 network JSON into offline neural conversation HTML & Markdown."""

import argparse
import json
import re
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATE_PATH = SKILL_ROOT / "assets" / "neural_template.html"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
from validate_network import validate_network  # noqa: E402


def safe_filename(text: str) -> str:
    """Keep Chinese/alphanumeric title readable while stripping OS-forbidden characters."""
    cleaned = re.sub(r'[\\/:*?"<>|\s]+', "_", text.strip())
    return cleaned.strip("_") or "conversation_network"


def build_markdown_handbook(data: dict) -> str:
    """Render a concise conversation handbook alongside the offline HTML map."""
    meta = data["meta"]
    anchor = data["anchor"]
    nodes_by_id = {n["id"]: n for n in data["nodes"]}
    cat_name = {
        "core": "核心锚点",
        "foundation": "先懂人话",
        "action": "推进步骤",
        "upgrade": "做得更好",
    }

    lines = [
        f"# {meta['title']} · 智网引路对话手册",
        "",
        f"> {meta['subtitle']}",
        "",
        f"- **你的原话**：`{anchor['raw_input']}`",
        f"- **真正目标**：{anchor['real_goal']}",
        "",
        "## 3 个马上能开的头（选一个方向复制第一句话）",
        "",
    ]
    for idx, op in enumerate(data["conversation_openers"], 1):
        lines.append(f"### 入口 {idx}：{op['label']}（{op['fit_for']}）")
        lines.append("")
        lines.append("```text")
        lines.append(op["first_message"])
        lines.append("```")
        lines.append("")

    lines.extend(["## 推荐聊天顺序", ""])
    for step in data["journey"]:
        node = nodes_by_id.get(step["node_id"], {})
        lines.append(f"{step['step']}. **{node.get('label', step['node_id'])}** — {step['goal']}")

    lines.extend(["", "## 各神经元三轮聊天接力", ""])
    for node in data["nodes"]:
        badge = cat_name.get(node["category"], node["category"])
        lines.append(f"### [{badge}] {node['label']}")
        lines.append("")
        lines.append(f"- **人话看懂**：{node['plain_explain']}")
        if node.get("jargon_buster"):
            lines.append(f"- **划掉黑话**：{node['jargon_buster']}")
        if node.get("better_guide"):
            bg = node["better_guide"]
            lines.append(f"- **随便问 60 分**：{bg['score_60']}")
            lines.append(f"- **这样聊 95 分**：{bg['score_95']}")
            lines.append(f"- **10 秒自查**：{bg['check_item']}")
        if node.get("prompts"):
            lines.append("- **直接复制发给 AI 的对话接力**：")
            for p in node["prompts"]:
                lines.append(f"  - **{p['stage_label']}**：`{p['message']}`")
                lines.append(f"    - *AI 会回你*：{p['expected_reply']}")
                lines.append(f"    - *为什么有效*：{p['why_works']}")
        lines.append("")

    lines.extend(["## 诚实失败边界", ""])
    for idx, item in enumerate(data["failure_boundaries"], 1):
        lines.append(f"{idx}. **AI 猜不到的**：{item['boundary']}")
        lines.append(f"   - **你需要补做**：{item['user_action']}")

    return "\n".join(lines) + "\n"


def render_outputs(json_path: Path, out_dir: Path, prefix: str | None = None) -> tuple[Path, Path, float]:
    """Validate JSON and deterministically render offline HTML + Markdown handbook."""
    t0 = time.perf_counter()
    data = json.loads(json_path.read_text(encoding="utf-8-sig"))
    errors = validate_network(data)
    if errors:
        raise ValueError("Validation failed:\n" + "\n".join(f"- {e}" for e in errors))

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = template.replace("__NETWORK_TITLE__", data["meta"]["title"])
    html = html.replace("__NETWORK_DATA_JSON__", payload)

    out_dir.mkdir(parents=True, exist_ok=True)
    stem = safe_filename(prefix or data["meta"]["title"])
    html_path = out_dir / f"{stem}_神经元对话网.html"
    md_path = out_dir / f"{stem}_对话手册.md"

    html_path.write_text(html, encoding="utf-8")
    md_path.write_text(build_markdown_handbook(data), encoding="utf-8")
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return html_path, md_path, elapsed_ms


def main() -> int:
    parser = argparse.ArgumentParser(description="Render offline interactive neural conversation HTML from JSON.")
    parser.add_argument("json_path", help="Path to validated *_network.json")
    parser.add_argument("--out-dir", default=".", help="Output directory for HTML and Markdown")
    parser.add_argument("--prefix", default=None, help="Optional filename prefix")
    args = parser.parse_args()

    json_path = Path(args.json_path)
    out_dir = Path(args.out_dir)
    if not json_path.is_file():
        print(f"ERROR: JSON not found: {json_path}", file=sys.stderr)
        return 2

    try:
        html_path, md_path, elapsed_ms = render_outputs(json_path, out_dir, args.prefix)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"RENDERED OK in {elapsed_ms:.1f} ms")
    print(f"HTML: {html_path.resolve()}")
    print(f"MD:   {md_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
