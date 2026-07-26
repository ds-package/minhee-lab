#!/usr/bin/env python3
"""Parse an Obsidian vault's wikilinks/tags/titles into a graph + metrics JSON.

Usage: analyze_vault.py <vault_path> [output_json_path]
If output_json_path is omitted, prints JSON to stdout.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)")
INLINE_TAG_RE = re.compile(r"(?<!\w)#([a-zA-Z0-9_/-]+)")
FRONTMATTER_TAGS_RE = re.compile(r"^tags:\s*\[?([^\]\n]*)\]?", re.MULTILINE)
STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "is", "it",
    "이", "그", "저", "의", "가", "은", "는", "을", "를", "에", "와", "과", "도",
    "untitled", "note", "notes", "index",
}
SKIP_DIRS = {".obsidian", ".trash", ".git", "node_modules"}


def iter_markdown_files(vault_path):
    for root, dirs, files in os.walk(vault_path):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith(".md"):
                yield os.path.join(root, f)


def keywords_from_titles(titles, top_n=6):
    words = Counter()
    for t in titles:
        for w in re.split(r"[^\w가-힣]+", t.lower()):
            if w and w not in STOPWORDS and len(w) > 1:
                words[w] += 1
    return [w for w, _ in words.most_common(top_n)]


def find_clusters(nodes, adjacency):
    seen = set()
    clusters = []
    for start in nodes:
        if start in seen:
            continue
        stack = [start]
        component = []
        seen.add(start)
        while stack:
            cur = stack.pop()
            component.append(cur)
            for nxt in adjacency[cur]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        clusters.append(component)
    return clusters


def main():
    if len(sys.argv) < 2:
        print("Usage: analyze_vault.py <vault_path> [output_json_path]", file=sys.stderr)
        sys.exit(1)

    vault_path = os.path.expanduser(sys.argv[1])
    out_path = sys.argv[2] if len(sys.argv) > 2 else None

    titles_by_key = {}
    edges = set()
    tag_counter = Counter()
    adjacency = defaultdict(set)
    note_count = 0

    for path in iter_markdown_files(vault_path):
        note_count += 1
        title = os.path.splitext(os.path.basename(path))[0]
        key = title.lower()
        titles_by_key[key] = title

        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                content = fh.read()
        except OSError:
            continue

        for m in WIKILINK_RE.finditer(content):
            target = m.group(1).strip().lower()
            if target and target != key:
                edges.add((key, target))

        fm_match = FRONTMATTER_TAGS_RE.search(content[:500])
        if fm_match:
            for raw in fm_match.group(1).split(","):
                tag = raw.strip().strip("\"'#")
                if tag:
                    tag_counter[tag] += 1
        for m in INLINE_TAG_RE.finditer(content):
            tag_counter[m.group(1)] += 1

    all_keys = set(titles_by_key)
    for src, dst in edges:
        all_keys.add(src)
        all_keys.add(dst)
        adjacency[src].add(dst)
        adjacency[dst].add(src)

    degree = {k: len(adjacency[k]) for k in all_keys}
    orphan_notes = [titles_by_key.get(k, k) for k in titles_by_key if degree.get(k, 0) == 0]
    hub_notes = sorted(
        ((titles_by_key.get(k, k), degree[k]) for k in all_keys if degree[k] > 0),
        key=lambda x: -x[1],
    )[:15]

    clusters = find_clusters(all_keys, adjacency)
    clusters.sort(key=len, reverse=True)
    cluster_summaries = []
    for c in clusters[:10]:
        titles = [titles_by_key.get(k, k) for k in c]
        cluster_summaries.append({
            "size": len(c),
            "keywords": keywords_from_titles(titles),
            "sample_notes": titles[:8],
        })

    broken_links = sorted({k for k in all_keys if k not in titles_by_key})

    result = {
        "note_count": note_count,
        "link_count": len(edges),
        "orphan_count": len(orphan_notes),
        "orphan_notes": orphan_notes[:30],
        "hub_notes": [{"title": t, "degree": d} for t, d in hub_notes],
        "cluster_count": len(clusters),
        "clusters": cluster_summaries,
        "broken_links": broken_links[:30],
        "top_tags": [{"tag": t, "count": c} for t, c in tag_counter.most_common(20)],
        "graph": {
            "nodes": [{"id": titles_by_key.get(k, k), "degree": degree.get(k, 0)} for k in all_keys],
            "edges": [
                {"source": titles_by_key.get(s, s), "target": titles_by_key.get(t, t)}
                for s, t in edges
            ],
        },
    }

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(output)
    else:
        print(output)


if __name__ == "__main__":
    main()
