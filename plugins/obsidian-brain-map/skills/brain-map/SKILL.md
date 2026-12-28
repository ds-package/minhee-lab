---
description: Analyze an Obsidian vault's note-link graph (wikilinks, tags, titles) and turn the structure into a playful "character portrait" of how the person thinks, with a visual graph artifact.
---

# Brain Map

Turn an Obsidian vault's link structure into a fun, structure-grounded "portrait" of how someone thinks — not a real psychological assessment, framed explicitly as playful pattern-reading.

## Privacy default

The analysis script opens every note file locally to extract **wikilinks (`[[...]]`) and tags**, and writes only titles, links, tags, and counts to its output (any `#word` in a note's text counts as a tag). Do not read or quote note bodies yourself unless the user explicitly asks for deeper content analysis. State this default when you start.

## Steps

1. **Find the vault.** Run the auto-discovery script first — don't ask the user to type a path up front:
   ```
   python3 ${CLAUDE_PLUGIN_ROOT}/skills/brain-map/scripts/find_vault.py
   ```
   It searches common locations (`~`, `~/Documents`, `~/Projects`, `~/Desktop`, iCloud/Dropbox/OneDrive Obsidian folders) for `.obsidian` config directories — the one marker every Obsidian vault has — and reports each vault's `approx_note_count` plus any `entry_notes` found at its root (Dashboard, All Notes, Index, Home, MOC, etc.), which is a good "yep that's it" signal for the user.
   - **Exactly one vault found** → confirm briefly with the user before proceeding ("Found a vault at `<path>` with 99 notes, including `Read Dashboard.md` — use this?"), don't silently assume.
   - **Multiple vaults found** → list them (path + entry notes + note count) and ask which one.
   - **None found** → ask the user for the path directly; it may be somewhere the search doesn't cover.

2. **Run the extraction script** — don't count links/notes by hand, it's slow and error-prone on real vaults:
   ```
   python3 ${CLAUDE_PLUGIN_ROOT}/skills/brain-map/scripts/analyze_vault.py "<vault_path>" /tmp/brain-map-data.json
   ```
   Read the resulting JSON. It contains: `note_count`, `link_count`, `orphan_count` + `orphan_notes`, `hub_notes` (top 15 by degree), `cluster_count` + `clusters` (each with `size`, `keywords`, `sample_notes`), `top_tags`, `broken_links`, and a `graph` (nodes + edges) for visualization.

3. **Interpret by cross-referencing, never by restating a single number.** A weak observation says "you have 49 orphan notes." A real one says two signals collided and produces a claim neither signal states on its own. Work like this:

   - **Actually read the `orphan_notes` and `hub_notes` lists, don't just report their counts.** Group the orphan titles by naming pattern you can see — date-formatted entries (weekly/daily logs), person names, single-word meta notes, template/placeholder notes — and name what kind of thinking got abandoned, not just how much.
   - **Compare `top_tags` with `hub_notes` titles and cluster `keywords`.** `top_tags` gives tag names and counts only, not which notes carry each tag. If the most-used tags name topics that appear nowhere among the hub titles or cluster keywords, that divergence — heavily tagged vs. actually central — is a sharper finding than either list alone. Do not claim which notes a tag covers.
   - **Read the sizes of the largest clusters, not just `cluster_count`.** `clusters` lists only the 10 largest; estimate the tail from `cluster_count`, `note_count`, and `orphan_count` (each orphan is a one-note cluster inside `cluster_count`, and sizes include broken-link targets). Name the actual shape: one dominant cluster + a long tail of singles/pairs ("one web, many islands" — compartmentalized *and* integrative depending on the topic); several similar-sized mid clusters (genuinely siloed, no center); one cluster containing almost everything (fully integrative, no compartments). Pick the description that matches the real numbers instead of a generic "networked vs. siloed" line.
   - **`broken_links`** → separate genuine forward-references (a real future note already being planned) from template artifacts (placeholder words like a vault's own words for "link" or "filename" reused inside a template note) — only the former is a real observation.
   - Every observation is one sentence: a claim, immediately followed by the number(s) that back it. No padding, no fortune-cookie phrasing ("you are a curious soul") — if a sentence would apply to almost anyone's vault, cut it or make it more specific to this data.
   - Produce 4-6 observations this way, each from a different cross-reference, not 4-6 restatements of the same hub/orphan split.

4. **Build the visual output.** If an `artifact-design` skill is available in this session, load it first; otherwise build the output described below directly. Either way, don't reach for a generic dashboard template. A default that works well for this data shape (adapt, don't copy blindly if this vault's shape is different):
   - **Hero**: the single sharpest cross-referenced finding as the headline, not a generic title like "Your Brain Map."
   - **Visualization**: a self-contained canvas/SVG graph (no external libs), scoped to what's actually readable — the dominant cluster(s) plus all hub notes if the vault is large, with the rest rendered as a distinct visual class (not omitted silently — state what's excluded). Node size = degree; one accent reserved for connected/hub nodes; a muted, desaturated treatment for everything outside the main structure — the visual contrast should mirror the actual connected-vs-isolated split in the data.
   - **Choose a visual metaphor that follows from this vault's actual shape** (a dense web with scattered outliers reads as a constellation with dust; deep hierarchical folders might read as roots or strata; near-uniform small clusters might read as a city grid) — don't default to a generic chart/dashboard look, and don't reuse a metaphor from a previous run just because it worked once.
   - **Findings section**: 4-6 cards/blocks, each stating one cross-referenced observation from step 3 — not a restyled bullet list.
   - Explicit disclaimer line: this reads note-graph structure, not the person — take it as a fun mirror, not a verdict.
   - Avoid personality-test visual clichés (zodiac wheels, MBTI-style badge grids, progress-bar "traits") unless the data genuinely calls for that shape.

5. Keep the tone light and specific — the whole point is "huh, that's actually true," not therapy-speak or generic dashboard copy.
