#!/usr/bin/env python3
"""Build a static page (site/index.html) showing Bouncer's decision for every email.

    python3 build_site.py

Standard library only. The page is plain HTML with a few lines of JS for the
filter buttons, so it can be hosted free on GitHub Pages.
"""
from html import escape
from pathlib import Path

import triage

ROOT = Path(__file__).parent
SITE = ROOT / "site"

LABEL = {"draft": "Draft ready", "human": "Needs a person", "no_reply": "Not a customer"}

CSS = """
:root{--bg:#fafaf7;--ink:#1c1c1a;--mute:#6b6b66;--line:#e4e2da;--card:#fff;
--draft:#1d7a4b;--human:#b3541e;--none:#6b6b66}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:860px;margin:0 auto;padding:40px 20px 80px}
h1{font-size:2.2rem;margin:0 0 4px;letter-spacing:-.02em}
.lead{color:var(--mute);margin:0 0 28px;font-size:1.05rem}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:24px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.stat b{display:block;font-size:1.8rem;line-height:1.1}
.stat span{color:var(--mute);font-size:.9rem}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}
button{font:inherit;border:1px solid var(--line);background:var(--card);border-radius:999px;
padding:6px 14px;cursor:pointer;color:var(--ink)}
button[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}
button:focus-visible,summary:focus-visible{outline:2px solid #2b6cb0;outline-offset:2px}
details{background:var(--card);border:1px solid var(--line);border-radius:10px;margin-bottom:8px}
summary{cursor:pointer;padding:12px 16px;display:flex;gap:10px;align-items:center;list-style:none}
summary::-webkit-details-marker{display:none}
.id{font-variant-numeric:tabular-nums;color:var(--mute);width:2.6rem}
.subj{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.badge{font-size:.8rem;font-weight:600;padding:2px 10px;border-radius:999px;border:1px solid currentColor;white-space:nowrap}
.draft{color:var(--draft)}.human{color:var(--human)}.no_reply{color:var(--none)}
.urgent{background:var(--human);color:#fff;border-color:var(--human)}
.body{padding:0 16px 16px;border-top:1px solid var(--line)}
.body p{margin:12px 0 4px}
.k{color:var(--mute);font-size:.8rem;text-transform:uppercase;letter-spacing:.06em}
blockquote{margin:4px 0;padding:8px 12px;border-left:3px solid var(--line);background:#f6f5f0}
pre{white-space:pre-wrap;background:#f6f5f0;padding:12px;border-radius:8px;margin:4px 0;font:inherit;font-size:.95rem}
footer{margin-top:32px;color:var(--mute);font-size:.9rem}
@media(max-width:560px){.stats{grid-template-columns:1fr}}
"""

JS = """
const btns=document.querySelectorAll('button[data-f]'),items=document.querySelectorAll('details');
btns.forEach(b=>b.addEventListener('click',()=>{
  btns.forEach(x=>x.setAttribute('aria-pressed',x===b));
  items.forEach(d=>{d.hidden=!(b.dataset.f==='all'||d.dataset.a===b.dataset.f||
    (b.dataset.f==='urgent'&&d.dataset.p==='urgent'))});
}));
"""


def card(r):
    flags = f"<p><span class=k>Flags</span><br>{escape(', '.join(r['risk_flags']))}</p>" if r["risk_flags"] else ""
    draft = f"<p><span class=k>Draft reply</span></p><pre>{escape(r['draft'])}</pre>" if r["draft"] else \
        "<p><span class=k>Draft reply</span><br>None. A person writes this one.</p>" if r["action"] == "human" else ""
    urgent = '<span class="badge urgent">Urgent</span>' if r["priority"] == "urgent" else ""
    return f"""<details data-a="{r['action']}" data-p="{r['priority']}">
<summary><span class=id>{escape(r['id'])}</span><span class=subj>{escape(r['subject'])}</span>
{urgent}<span class="badge {r['action']}">{LABEL[r['action']]}</span></summary>
<div class=body>
<p><span class=k>Email (personal data removed)</span></p><blockquote>{escape(r['masked_body'])}</blockquote>
<p><span class=k>Why</span><br>{escape(r['reason'])}</p>
<p><span class=k>Goes to</span><br>{escape(r['route_to'])}</p>{flags}{draft}
</div></details>"""


def build():
    results, asof = triage.run()
    n = {a: sum(r["action"] == a for r in results) for a in LABEL}
    urgent = sum(r["priority"] == "urgent" for r in results)
    cards = "\n".join(card(r) for r in results)
    page = f"""<!doctype html><html lang=en><head><meta charset=utf-8><link rel=icon href="data:,">
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Bouncer: which support emails are safe to auto-reply to?</title>
<style>{CSS}</style></head><body><main>
<h1>Bouncer</h1>
<p class=lead>One day of a support inbox ({len(results)} emails, invented data). For each email: is it safe to answer
automatically, or does a person need to handle it?</p>
<div class=stats>
<div class=stat><b>{n['draft']}</b><span>drafts ready to approve</span></div>
<div class=stat><b>{n['human']}</b><span>need a person ({urgent} urgent)</span></div>
<div class=stat><b>{n['no_reply']}</b><span>not customers</span></div></div>
<div class=filters role=group aria-label="Filter emails">
<button data-f=all aria-pressed=true>All {len(results)}</button>
<button data-f=draft aria-pressed=false>Drafts</button>
<button data-f=human aria-pressed=false>Needs a person</button>
<button data-f=urgent aria-pressed=false>Urgent</button>
<button data-f=no_reply aria-pressed=false>Not customers</button></div>
{cards}
<footer>Ticket data as of {asof:%d %b %Y, %H:%M} IST. Every email arrived after that snapshot, so drafts say
"as per our records". ID numbers and phone numbers are removed.</footer>
</main><script>{JS}</script></body></html>"""
    SITE.mkdir(exist_ok=True)
    (SITE / "index.html").write_text(page, encoding="utf-8")
    return SITE / "index.html"


if __name__ == "__main__":
    print(f"wrote {build()}")
