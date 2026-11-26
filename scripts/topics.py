#!/usr/bin/env python3
"""Topic queue helper for AI Tool Scout (stdlib only).

  topics.py next [-n 3] [--type best|vs|review|alt]   show next pending topic(s) (skips already-published slugs)
  topics.py scaffold <slug>                            write content/posts/<slug>.md with prefilled front matter + body skeleton
  topics.py done <slug>                                move topic from queue/topics.txt to queue/used.txt (post file must exist)
  topics.py add "<title>" --type best|vs|review|alt [--tags a,b] [--tools slug,slug]   add a new topic to the queue
  topics.py check                                      validate every post's front matter / structure; exit 1 on problems
  topics.py stats                                      pending / used / published counts

Run from anywhere; paths are relative to the repo root.
"""
import argparse, datetime as dt, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE, USED, POSTS = ROOT / "queue/topics.txt", ROOT / "queue/used.txt", ROOT / "content/posts"
CATS = {"best": "Best Of", "vs": "Comparisons", "review": "Reviews", "alt": "Alternatives"}
FIELDS = ["slug", "type", "title", "category", "tags", "tools"]


def slugify(t):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t.lower())).strip("-")


def read_queue():
    rows = []
    for line in QUEUE.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        parts += [""] * (len(FIELDS) - len(parts))
        rows.append(dict(zip(FIELDS, parts)))
    return rows


def write_queue(rows):
    header = [l for l in QUEUE.read_text().splitlines() if l.startswith("#")]
    QUEUE.write_text("\n".join(header + [" | ".join(r[f] for f in FIELDS) for r in rows]) + "\n")


def used_slugs():
    s = set()
    if USED.exists():
        for line in USED.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                s.add(line.split("|")[0].strip())
    return s


def published():
    return {p.stem for p in POSTS.glob("*.md") if p.name != "_index.md"}


def pending():
    done = used_slugs() | published()
    return [r for r in read_queue() if r["slug"] not in done]


def cmd_next(a):
    rows = [r for r in pending() if not a.type or r["type"] == a.type]
    if not rows:
        print("QUEUE EMPTY: add topics with `topics.py add`"); return 0
    for r in rows[: a.n]:
        print(json.dumps(r))
    return 0


def cmd_scaffold(a):
    r = next((x for x in read_queue() if x["slug"] == a.slug), None)
    if not r:
        sys.exit(f"slug not in queue: {a.slug}")
    path = POSTS / f"{r['slug']}.md"
    if path.exists():
        sys.exit(f"exists: {path}")
    tags = [t.strip() for t in r["tags"].split(",") if t.strip()]
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    fm = ["---", f'title: "{r["title"]}"', 'description: "TODO: 140-160 char meta description with the primary keyword"',
          f"date: {now}", "draft: false", f"slug: {r['slug']}", f'categories: ["{r["category"]}"]',
          "tags: [" + ", ".join(f'"{t}"' for t in tags) + "]", f'primary_keyword: "{r["title"].lower()}"']
    if r["type"] == "review" and r["tools"]:
        fm += ["# review:            # optional: only with a real, editorial rating", f"#   item: \"{r['title'].replace(' Review','')}\"", "#   rating: 4.0"]
    fm += ["---", ""]
    body = ("{{< verdict >}}\n**Short answer:** TODO (2-3 sentences, who it's for and the pick).\n{{< /verdict >}}\n\n"
            "## Quick comparison\n\n| Tool | Best for | Standout | Watch out for |\n|---|---|---|---|\n\n"
            "{{< adslot >}}\n\n## 1. Tool name\n\n**Best for:** ...\n\n**Pros**\n- ...\n\n**Cons**\n- ...\n\n"
            "## How to choose\n\n## FAQ\n\n### Question?\nAnswer.\n\n## Final recommendation\n")
    path.write_text("\n".join(fm) + body)
    print(path)
    return 0


def cmd_done(a):
    rows = read_queue()
    if not any(r["slug"] == a.slug for r in rows):
        sys.exit(f"slug not in queue: {a.slug}")
    post = POSTS / f"{a.slug}.md"
    if not post.exists():
        sys.exit(f"post file missing: {post}")
    write_queue([r for r in rows if r["slug"] != a.slug])
    with USED.open("a") as f:
        f.write(f"{a.slug} | {dt.date.today().isoformat()} | content/posts/{a.slug}.md\n")
    print(f"marked done: {a.slug}")
    return 0


def cmd_add(a):
    slug = slugify(a.title)
    if slug in used_slugs() | published() | {r["slug"] for r in read_queue()}:
        sys.exit(f"duplicate: {slug}")
    with QUEUE.open("a") as f:
        f.write(" | ".join([slug, a.type, a.title, CATS[a.type], a.tags, a.tools]) + "\n")
    print(f"added: {slug}")
    return 0


def cmd_check(a):
    bad = 0
    tools = json.loads((ROOT / "data/affiliates.json").read_text())
    for p in sorted(POSTS.glob("*.md")):
        if p.name == "_index.md":
            continue
        t = p.read_text()
        m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
        errs = []
        if not m:
            errs.append("no front matter")
        else:
            fm, body = m.groups()
            for k in ("title", "description", "date", "categories", "tags", "slug"):
                if not re.search(rf"^{k}:", fm, re.M):
                    errs.append(f"missing {k}")
            if "TODO" in t:
                errs.append("contains TODO")
            d = re.search(r'^description:\s*"?(.*?)"?\s*$', fm, re.M)
            if d and not 80 <= len(d.group(1)) <= 170:
                errs.append(f"description length {len(d.group(1))} (want 80-170)")
            words = len(re.sub(r"\{\{.*?\}\}", "", body).split())
            if words < 1000:
                errs.append(f"only {words} words (want 1000+, target 1200-1800)")
            if body.count("\n## ") < 4:
                errs.append("fewer than 4 H2 sections")
            if "| ---" not in body and "|---" not in body:
                errs.append("no comparison table")
            if not re.search(r"^## .*FAQ", body, re.M | re.I):
                errs.append("no FAQ section")
            for s in re.findall(r'\{\{<\s*aff\s+"([^"]+)"', body):
                if s not in tools:
                    errs.append(f"unknown aff slug {s}")
        if errs:
            bad += 1
            print(f"{p.name}: " + "; ".join(errs))
    print("OK" if not bad else f"{bad} post(s) with problems")
    return 1 if bad else 0


def cmd_stats(a):
    print(f"pending={len(pending())} used={len(used_slugs())} published={len(published())}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    n = sp.add_parser("next"); n.add_argument("-n", type=int, default=1); n.add_argument("--type", choices=CATS); n.set_defaults(f=cmd_next)
    s = sp.add_parser("scaffold"); s.add_argument("slug"); s.set_defaults(f=cmd_scaffold)
    d = sp.add_parser("done"); d.add_argument("slug"); d.set_defaults(f=cmd_done)
    ad = sp.add_parser("add"); ad.add_argument("title"); ad.add_argument("--type", required=True, choices=CATS)
    ad.add_argument("--tags", default=""); ad.add_argument("--tools", default=""); ad.set_defaults(f=cmd_add)
    sp.add_parser("check").set_defaults(f=cmd_check)
    sp.add_parser("stats").set_defaults(f=cmd_stats)
    a = ap.parse_args()
    sys.exit(a.f(a))


if __name__ == "__main__":
    main()
