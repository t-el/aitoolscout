# Post style guide (for the publishing bot)

Every post is one file: `content/posts/<slug>.md`. The slug in the file name, the `slug:` field and the queue must match.

## Front matter (exact)

```yaml
---
title: "Best AI Meeting Note Takers"            # = queue title; <= 65 chars if possible
description: "140-160 chars. Primary keyword once, a concrete benefit, no clickbait."
date: 2026-11-27T08:00:00Z                       # UTC, ISO 8601; use the real publish time (future dates are NOT built)
draft: false
slug: best-ai-meeting-note-takers
categories: ["Best Of"]                          # exactly one of: Best Of | Comparisons | Reviews | Alternatives
tags: ["meetings", "transcription", "otter"]     # 3-6, lowercase
primary_keyword: "best ai meeting note takers"
# Optional, ONLY for single-product reviews with a real editorial rating (adds schema.org Review markup):
# review:
#   item: "Fathom"
#   rating: 4.2          # 1-5
---
```

## Body structure (1200-1800 words)

1. `{{< verdict >}} **Short answer:** ... {{< /verdict >}}`: the pick in 2-3 sentences, with who it is for.
2. 2-3 intro sentences + an honesty note: prices and limits change; check the vendor page.
3. `## Quick comparison`: markdown table (Tool | Best for | Standout | Watch out for).
4. `## What to look for` (best-of) / `## Key differences` (vs) / `## What it is` (review) / `## Why look for an alternative` (alternatives).
5. `{{< adslot >}}` once, roughly after the first third of the article.
6. One `## N. Tool` section per tool (best-of, alternatives) with `**Best for:**`, `**Pros**` list, `**Cons**` list. For `vs` posts: one section per dimension (pricing model, features, ease of use, team fit) and Pros/Cons per tool.
7. `## How to choose`: concrete decision rules by reader type.
8. `## FAQ`: 4-5 `### Question?` entries with 2-3 sentence answers.
9. `## Final recommendation`: 3-4 sentences.

## Affiliate links

Use the shortcode on the first mention of a tool in each major section and in the verdict/final recommendation (not on every mention):

```
{{< aff "fathom" >}}Fathom{{< /aff >}}        or        {{< aff "fathom" "Try Fathom" >}}
```

The slug must exist in `data/affiliates.json`. To add a tool: add an entry (`name`, `url`, `is_affiliate_link`). Put the user's affiliate link in `url` once they have one; until then it is the vendor's own site. Links render with `rel="sponsored nofollow noopener"`.

Link to other posts with `[text]({{< relref "other-slug.md" >}})` (never a root-absolute path: the site may live under a sub-path).

## Honesty rules (these protect affiliate-program and AdSense approval)

- Do not claim hands-on testing, benchmarks, screenshots or personal experience that did not happen. Describe what the tool is designed to do and what its public docs say.
- No made-up prices, plan limits, ratings, statistics, user counts or quotes. When unsure, say "check the current pricing page" or leave it out.
- Every post needs real downsides for every tool.
- Each post must differ in structure and examples from the previous ones: no copy-paste intros, vary the section order within the template, vary the decision rules.
- Never write about a tool the bot cannot find public information on.
