#!/usr/bin/env python3
"""Deterministic validator for ai-synapse-guide v2 network JSON."""

import argparse
import json
import sys
from collections import deque
from pathlib import Path

VALID_CATEGORIES = {"core", "foundation", "action", "upgrade"}
VALID_STAGES = {"starter", "advance", "polish"}


def validate_network(data: dict) -> list[str]:
    """Validate v2 conversation network schema, prompt relays, openers, and connectivity."""
    errors: list[str] = []

    for key in ("meta", "anchor", "conversation_openers", "nodes", "edges", "journey", "failure_boundaries"):
        if key not in data:
            errors.append(f"Missing top-level required field: '{key}'")
    if errors:
        return errors

    meta = data["meta"]
    for key in ("title", "subtitle", "domain", "target_user", "summary_4lines"):
        if not meta.get(key):
            errors.append(f"meta.{key} must be non-empty")
    if not isinstance(meta.get("summary_4lines"), list) or not (3 <= len(meta["summary_4lines"]) <= 5):
        errors.append("meta.summary_4lines must be a list of 3 to 5 plain-language lines")

    anchor = data["anchor"]
    for key in ("raw_input", "real_goal", "first_step_hint", "first_prompt_copy"):
        if not isinstance(anchor.get(key), str) or not anchor[key].strip():
            errors.append(f"anchor.{key} must be a non-empty string")

    nodes = data["nodes"]
    if not isinstance(nodes, list) or not (8 <= len(nodes) <= 16):
        errors.append(f"nodes must contain 8 to 16 items (got {len(nodes) if isinstance(nodes, list) else 'non-list'})")
        return errors

    node_map: dict[str, dict] = {}
    cat_counts = {c: 0 for c in VALID_CATEGORIES}

    for idx, node in enumerate(nodes):
        nid = node.get("id")
        if not isinstance(nid, str) or not nid.strip():
            errors.append(f"nodes[{idx}] missing valid string 'id'")
            continue
        if nid in node_map:
            errors.append(f"Duplicate node id: '{nid}'")
        node_map[nid] = node

        for req in ("label", "category", "layer", "plain_explain", "importance"):
            if req not in node or node[req] in (None, ""):
                errors.append(f"Node '{nid}' missing '{req}'")

        cat = node.get("category")
        if cat not in VALID_CATEGORIES:
            errors.append(f"Node '{nid}' has invalid category '{cat}'")
        else:
            cat_counts[cat] += 1

        if cat != "core":
            bg = node.get("better_guide")
            if not isinstance(bg, dict):
                errors.append(f"Non-core node '{nid}' must include 'better_guide'")
            else:
                for k in ("score_60", "score_95", "check_item"):
                    if not isinstance(bg.get(k), str) or len(bg[k].strip()) < 6:
                        errors.append(f"Node '{nid}' better_guide.{k} is missing or too short")

            prompts = node.get("prompts")
            if not isinstance(prompts, list) or not (2 <= len(prompts) <= 3):
                errors.append(f"Non-core node '{nid}' must have 2 to 3 prompt relays")
            else:
                seen_stages = set()
                for p_idx, p in enumerate(prompts):
                    stage = p.get("stage")
                    if stage not in VALID_STAGES:
                        errors.append(f"Node '{nid}' prompts[{p_idx}] invalid stage '{stage}'")
                    if stage in seen_stages:
                        errors.append(f"Node '{nid}' has duplicate prompt stage '{stage}'")
                    seen_stages.add(stage)
                    for pk in ("stage_label", "message", "expected_reply", "why_works"):
                        if not isinstance(p.get(pk), str) or len(p[pk].strip()) < 4:
                            errors.append(f"Node '{nid}' prompts[{p_idx}].{pk} missing or too short")

    if cat_counts["core"] != 1:
        errors.append(f"Exactly 1 'core' node is required (got {cat_counts['core']})")
    if cat_counts["foundation"] < 2:
        errors.append(f"At least 2 'foundation' nodes required (got {cat_counts['foundation']})")
    if cat_counts["action"] < 3:
        errors.append(f"At least 3 'action' nodes required (got {cat_counts['action']})")
    if cat_counts["upgrade"] < 2:
        errors.append(f"At least 2 'upgrade' nodes required (got {cat_counts['upgrade']})")

    openers = data["conversation_openers"]
    if not isinstance(openers, list) or len(openers) < 3:
        errors.append("conversation_openers must include at least 3 beginner conversation starters")
    else:
        for o_idx, op in enumerate(openers):
            for ok in ("label", "fit_for", "first_message", "target_node_id"):
                if not isinstance(op.get(ok), str) or not op[ok].strip():
                    errors.append(f"conversation_openers[{o_idx}].{ok} must be non-empty")
            if op.get("target_node_id") not in node_map:
                errors.append(f"conversation_openers[{o_idx}].target_node_id '{op.get('target_node_id')}' unknown")

    edges = data["edges"]
    if not isinstance(edges, list) or len(edges) < len(nodes) - 1:
        errors.append("edges list is missing or too sparse to connect the network")
        return errors

    adj: dict[str, set[str]] = {nid: set() for nid in node_map}
    for e_idx, edge in enumerate(edges):
        src = edge.get("source")
        tgt = edge.get("target")
        rel = edge.get("relation")
        if src not in node_map:
            errors.append(f"edges[{e_idx}] unknown source '{src}'")
        if tgt not in node_map:
            errors.append(f"edges[{e_idx}] unknown target '{tgt}'")
        if src == tgt:
            errors.append(f"edges[{e_idx}] self-loop on '{src}'")
        if not isinstance(rel, str) or not rel.strip():
            errors.append(f"edges[{e_idx}] missing relation label")
        if src in adj and tgt in adj:
            adj[src].add(tgt)
            adj[tgt].add(src)

    if node_map:
        start_id = next((n["id"] for n in nodes if n.get("category") == "core"), next(iter(node_map)))
        visited = {start_id}
        q = deque([start_id])
        while q:
            cur = q.popleft()
            for nxt in adj[cur]:
                if nxt not in visited:
                    visited.add(nxt)
                    q.append(nxt)
        isolated = sorted(set(node_map) - visited)
        if isolated:
            errors.append(f"Disconnected nodes unreachable from core: {isolated}")

    journey = data["journey"]
    if not isinstance(journey, list) or len(journey) < 4:
        errors.append("journey must have at least 4 ordered steps")
    else:
        for j_idx, item in enumerate(journey):
            if item.get("node_id") not in node_map:
                errors.append(f"journey[{j_idx}] references unknown node_id '{item.get('node_id')}'")
            if not isinstance(item.get("goal"), str) or not item["goal"].strip():
                errors.append(f"journey[{j_idx}] missing goal")

    fb = data["failure_boundaries"]
    if not isinstance(fb, list) or len(fb) < 2:
        errors.append("failure_boundaries must include at least 2 honest boundary items")
    else:
        for f_idx, item in enumerate(fb):
            if not isinstance(item.get("boundary"), str) or len(item["boundary"].strip()) < 8:
                errors.append(f"failure_boundaries[{f_idx}].boundary missing or too short")
            if not isinstance(item.get("user_action"), str) or len(item["user_action"].strip()) < 6:
                errors.append(f"failure_boundaries[{f_idx}].user_action missing or too short")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an ai-synapse-guide v2 network JSON file.")
    parser.add_argument("json_path", help="Path to *_network.json")
    args = parser.parse_args()

    path = Path(args.json_path)
    if not path.is_file():
        print(f"ERROR: File not found: {path}", file=sys.stderr)
        return 2

    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        print(f"ERROR: Invalid JSON in {path}: {exc}", file=sys.stderr)
        return 2

    errors = validate_network(data)
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} issue(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    prompts_count = sum(len(n.get("prompts", [])) for n in data["nodes"])
    print(
        f"VALIDATION OK: '{data['meta']['title']}' | "
        f"openers={len(data['conversation_openers'])} | "
        f"nodes={len(data['nodes'])} | edges={len(data['edges'])} | "
        f"prompts={prompts_count} | journey={len(data['journey'])} | "
        f"boundaries={len(data['failure_boundaries'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
