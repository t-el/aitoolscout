# AI Tool Scout

Affiliate-focused reviews, comparisons, "best of" lists and alternatives for AI tools and software.
**Hugo + PaperMod -> GitHub Actions -> GitHub Pages.**

```
Publishing bot (Grok Bot routine) writes content/posts/<slug>.md + updates queue/
        │  push to main
        ▼
GitHub Actions: .github/workflows/deploy.yml (hugo --minify) ──▶ GitHub Pages
```

There is **no LLM call inside GitHub Actions and no API key**. Posts are written by the scheduled publishing bot, which commits them to `main`; every push to `main` builds and deploys the site.

## Repo map

| Path | Purpose |
|---|---|
| `hugo.toml` | Site config: name, SEO, menus, monetization params (empty value = block hidden). |
| `content/posts/` | One markdown file per article. |
| `content/about/`, `privacy.md`, `affiliate-disclosure.md`, `contact.md` | Required trust pages for affiliate programs and AdSense. Review and edit the wording. |
| `queue/topics.txt` | Pending topics (113 buyer-intent topics: best-of, X vs Y, reviews, alternatives). |
| `queue/used.txt` | Topics already published. |
| `scripts/topics.py` | Queue helper: `next`, `scaffold`, `done`, `add`, `check`, `stats`. |
| `data/affiliates.json` | Tool slug -> name + URL used by the `aff` shortcode. **Put your affiliate links here.** |
| `layouts/_shortcodes/` | `aff` (affiliate link), `adslot` (in-article ad), `verdict` (summary box). |
| `layouts/_partials/` | AdSense loader, optional schema.org `Review` JSON-LD, bottom ad slot and disclosure line. |
| `docs/post-style.md` | The **post template and rules** the bot follows. |
| `.github/workflows/deploy.yml` | Build + deploy on every push to `main` (and manual run). |

Built-in SEO: OpenGraph + Twitter cards, schema.org `BlogPosting` + breadcrumbs (PaperMod), optional `Review` markup, `sitemap.xml`, `robots.txt` (points at the sitemap), RSS, categories/tags, search, clean URLs (`/<slug>/`).

## Publishing flow (what the bot does each run)

```bash
cd /workspace/aitoolscout          # local clone on the box
git pull                           # (or re-sync from GitHub first)
python3 scripts/topics.py next -n 1            # prints the next pending topic as JSON
python3 scripts/topics.py scaffold <slug>      # creates content/posts/<slug>.md with front matter + skeleton
# ... write the full article following docs/post-style.md (replace every TODO) ...
python3 scripts/topics.py check                # validates front matter, length, table, FAQ, aff slugs
hugo --minify                                  # must build with no errors
python3 scripts/topics.py done <slug>          # moves the topic from queue/topics.txt to queue/used.txt
# then push these three files to main in ONE commit (GitHub connector push_files):
#   content/posts/<slug>.md  queue/topics.txt  queue/used.txt
```

Pushing to `main` triggers the deploy workflow; the post is live a minute or two later.
Add more topics any time: `python3 scripts/topics.py add "Best AI Tools for X" --type best --tags "x,y" --tools "chatgpt,claude"` (types: `best`, `vs`, `review`, `alt`). `next --type vs` picks a specific kind so formats stay mixed.

### Post format

See [`docs/post-style.md`](docs/post-style.md). Front matter:

```yaml
---
title: "..."
description: "140-160 chars"
date: 2026-11-27T08:00:00Z      # UTC; future dates are not built
draft: false
slug: same-as-filename
categories: ["Best Of"]         # Best Of | Comparisons | Reviews | Alternatives
tags: ["a", "b", "c"]
primary_keyword: "..."
---
```

## One-time setup

### 1. GitHub Pages
Repo **Settings -> Pages -> Build and deployment -> Source: GitHub Actions**. Then run the *Deploy Hugo site to GitHub Pages* workflow (Actions tab -> Run workflow) if it has not run yet. The site is served at `https://t-el.github.io/aitoolscout/`; CI injects the base URL automatically.

### 2. Custom domain (recommended before applying to AdSense)
1. Buy a domain; add a `CNAME` record pointing to `t-el.github.io` (apex domains: GitHub's A records).
2. **Settings -> Pages -> Custom domain**, then tick **Enforce HTTPS**.
3. Update `baseURL` in `hugo.toml` (CI also picks it up automatically).

### 3. Affiliate programs
Apply with the live site (the About, Privacy and Disclosure pages already exist). Good software programs to start with: Jasper, Writesonic, Copy.ai, Semrush, Surfer, Descript, ElevenLabs, Synthesia, HeyGen, Fireflies, Zapier, Make, Canva and Notion (many are run through PartnerStack, Impact or their own program page; terms change, so read each one). After approval, paste your tracking URL into `url` in `data/affiliates.json` and set `is_affiliate_link` to `true`. Every `{{< aff "slug" >}}` in all posts updates at once. Keep the disclosure page accurate.

### 4. Google AdSense
Apply once you have roughly 20-30 solid posts, a custom domain, and the trust pages live (AdSense generally does not approve `github.io` subdomains). After approval, set in `hugo.toml`:
```toml
adsenseClient = "ca-pub-XXXXXXXXXXXXXXXX"
adsenseSlotInArticle = "1234567890"
adsenseSlotBottom = "0987654321"
```
and add your publisher line to a new `static/ads.txt`. Until those are set, no ad code and no empty boxes render. `showAdPlaceholders = true` shows dashed boxes for layout testing only. In the EEA/UK you need a consent management platform for personalized ads (Google's free one in AdSense works).

### 5. Google Search Console + Bing Webmaster
Add the site as a property, verify (DNS record for a domain property, or an HTML meta tag in `layouts/_partials/extend_head.html`), submit `/sitemap.xml`, and request indexing of the first posts. Add a 1200x630 `static/images/og-default.png` and uncomment `images` in `hugo.toml` for better social previews.

### 6. Newsletter (optional)
Create a free Beehiiv/Buttondown/MailerLite form and put its form action URL in `newsletterAction`.

## Realistic expectations and quality (please read)

- A new site typically takes **3-6 months** to be trusted and rank. $1k/month in the first month is very unlikely; plan for it to grow over many months, and treat affiliate sign-ups (approved programs) as the first milestone.
- Google's **spam policy on scaled content abuse** targets mass-produced pages written mainly to rank, however they are produced. **Quality beats volume.** Start with **1-2 posts per day** (not hourly), and only increase if the posts keep ranking and getting clicks. If impressions flatline or pages go "Crawled - currently not indexed", slow down and improve existing posts instead.
- Improve what exists: add real screenshots and first-hand notes where you truly tested a tool, update prices and features, add internal links, and prune weak pages.
- Do not fabricate testing, prices, or ratings (the style guide forbids it). Affiliate programs and AdSense both reject sites that mislead.
- Revisit posts every few months; software pricing changes constantly.

## Local development
```bash
git clone https://github.com/adityatelange/hugo-PaperMod themes/PaperMod
git -C themes/PaperMod checkout 118119693d8b5ac211b939775678310973bcb232
hugo server -D          # http://localhost:1313
hugo --minify           # production build into ./public
```
(The theme is fetched in CI, pinned to that commit, and is git-ignored here.)
