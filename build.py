#!/usr/bin/env python3
"""Build the AI fast path lesson pages from the todo update log.

The lesson text is never edited here: it is parsed out of the update log and
rendered. Inline formatting only (bold, inline code, links, lists, code
fences). Run it again after a new day is written:

    python3 build.py /path/to/updates.json
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figures

ROOT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- parsing


def esc(s):
    return html.escape(s, quote=False)


URL_RE = re.compile(r'https?://[^\s<>"]+')


def linkify(text):
    out = []
    pos = 0
    for m in URL_RE.finditer(text):
        url = m.group(0)
        trail = ''
        while url and url[-1] in '.,;:)':
            trail = url[-1] + trail
            url = url[:-1]
        out.append(text[pos:m.start()])
        out.append('<a href="%s">%s</a>' % (esc(url), esc(url)))
        out.append(trail)
        pos = m.end()
    out.append(text[pos:])
    return ''.join(out)


def inline(text):
    text = esc(text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    return linkify(text)


def render_blocks(lines):
    """Render a list of source lines into HTML blocks."""
    out = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.lstrip().startswith('```'):
            lang = line.strip().strip('`').strip() or 'text'
            i += 1
            code = []
            while i < n and not lines[i].lstrip().startswith('```'):
                code.append(lines[i].rstrip('\n'))
                i += 1
            i += 1
            body = esc('\n'.join(code))
            out.append(
                '<div class="code"><div class="code-bar"><span class="code-lang">%s</span>'
                '<button class="copy" type="button">Copy</button></div>'
                '<pre><code>%s</code></pre></div>' % (esc(lang), body)
            )
            continue
        if re.match(r'^\s*[-*]\s+', line):
            items = []
            while i < n and re.match(r'^\s*[-*]\s+', lines[i]):
                items.append(re.sub(r'^\s*[-*]\s+', '', lines[i].rstrip()))
                i += 1
            out.append('<ul class="plain">%s</ul>' % ''.join('<li>%s</li>' % inline(x) for x in items))
            continue
        if re.match(r'^\s*\d+\.\s+', line):
            items = []
            while i < n and re.match(r'^\s*\d+\.\s+', lines[i]):
                items.append(re.sub(r'^\s*\d+\.\s+', '', lines[i].rstrip()))
                i += 1
            out.append('<ol class="plain">%s</ol>' % ''.join('<li>%s</li>' % inline(x) for x in items))
            continue
        para = [line]
        i += 1
        while i < n and lines[i].strip() and not re.match(r'^\s*([-*]|\d+\.)\s+', lines[i]) and not lines[i].lstrip().startswith('```'):
            para.append(lines[i].rstrip())
            i += 1
        out.append('<p>%s</p>' % inline(' '.join(x.strip() for x in para)))
    return '\n'.join(out)


def parse_plan(body):
    """Split one '## Day N: date' block into numbered sections."""
    lines = body.split('\n')
    date = ''
    sections = []
    current = None
    for line in lines:
        m = re.match(r'^## Day \d+:\s*(.+)$', line)
        if m:
            date = m.group(1).strip()
            continue
        m = re.match(r'^\*\*(\d)\.\s*(.+?)\*\*\s*$', line)
        if m:
            current = {'num': int(m.group(1)), 'title': m.group(2).strip(), 'lines': []}
            sections.append(current)
            continue
        if current is not None:
            current['lines'].append(line)
    return date, sections


def parse_videos(body):
    """Split one '## Day N · date — topic' block into video items."""
    lines = body.split('\n')
    topic = ''
    date = ''
    m = re.match(r'^## Day \d+\s*·\s*(.+?)\s*—\s*(.+)$', lines[0])
    if m:
        date, topic = m.group(1).strip(), m.group(2).strip()
    items = []
    cur = None
    for line in lines[1:]:
        if line.strip() == '---':
            break
        m = re.match(r'^\d+\.\s*\*\*(.+?)\*\*\s*(?:—\s*(.*))?$', line.strip())
        if m:
            cur = {'title': m.group(1).strip(), 'meta': (m.group(2) or '').strip(),
                   'url': '', 'stamp': '', 'watch': '', 'note': ''}
            items.append(cur)
            continue
        if cur is None:
            continue
        s = line.strip()
        if not s:
            continue
        mu = re.match(r'^(https?://\S+)\s*→\s*(.+)$', s)
        if mu and not cur['url']:
            cur['url'] = mu.group(1)
            cur['stamp'] = mu.group(2).strip()
            continue
        if s.startswith('Dekho:'):
            cur['watch'] = s[len('Dekho:'):].strip()
            continue
        if s.startswith('Note:'):
            cur['note'] = s[len('Note:'):].strip()
            continue
    return date, topic, items


# ---------------------------------------------------------------- layout

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0B0C0C">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<link rel="preload" href="{base}assets/fonts/inter-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/site.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230B0C0C'/%3E%3Cpath d='M8 22 L16 9 L24 22' stroke='%232FD3AC' stroke-width='2.4' fill='none'/%3E%3C/svg%3E">
</head>
<body>
<header class="top">
  <div class="top-in">
    <a class="wordmark" href="{home}">AI fast path <span>· week 1</span></a>
    <nav class="top-nav"><a href="{home}">All days</a></nav>
  </div>
</header>
<main class="wrap">
"""

FOOT = """</main>
<footer>
  <div class="wrap foot">
    <span>AI fast path · one hour a day · 16 Dec – 5 Jan</span>
    <span><a href="{home}">All days</a></span>
  </div>
</footer>
<script src="{base}assets/copy.js?v=2"></script>
</body>
</html>
"""


def head(title, desc, home, base=''):
    return HEAD.format(title=esc(title), desc=esc(desc), home=home, base=base)


def foot(home, base=''):
    return FOOT.format(home=home, base=base)


def day_path(n):
    return 'day/%d.html' % n


def href_day(n, prefix=''):
    return '%s/day/%d' % (prefix, n)


# ---------------------------------------------------------------- build

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else '/tmp/updates.json'
    updates = json.load(open(src))['updates']

    plans, videos, delivered = {}, {}, set()
    for u in updates:
        body = u['body']
        if re.match(r'^## Day \d+:', body):
            n = int(re.match(r'^## Day (\d+):', body).group(1))
            plans[n] = body
        elif re.match(r'^## Day \d+\s*·', body):
            n = int(re.match(r'^## Day (\d+)\s*·', body).group(1))
            videos[n] = body
        for m in re.finditer(r'Day (\d+) delivered', body):
            delivered.add(int(m.group(1)))

    days = sorted(plans)
    assert days, 'no day plans found'
    meta = {}
    for n in days:
        pdate, sections = parse_plan(plans[n])
        vdate, topic, items = parse_videos(videos[n]) if n in videos else (pdate, '', [])
        meta[n] = {'date': pdate or vdate, 'topic': topic, 'sections': sections, 'videos': items}

    # ---- day pages
    os.makedirs(os.path.join(ROOT, 'day'), exist_ok=True)
    for idx, n in enumerate(days):
        d = meta[n]
        prev_n = days[idx - 1] if idx > 0 else None
        next_n = days[idx + 1] if idx + 1 < len(days) else None
        parts = [head('Day %d · %s — AI fast path' % (n, d['topic']), 'Day %d of the AI fast path: %s.' % (n, d['topic']), '../', '../')]
        parts.append('<article class="day">')
        parts.append('<p class="label">AI fast path · Day %d</p>' % n)
        parts.append('<h1>%s</h1>' % inline(d['topic']))
        parts.append('<p class="meta" style="margin-top:14px">%s · week 1 · %s</p>' % (
            esc(d['date']), 'delivered' if n in delivered else 'scheduled'))
        img = os.path.join(ROOT, 'assets', 'day', '%d.png' % n)
        if os.path.exists(img):
            parts.append(
                '<figure class="figure"><a href="../assets/day/%d.png" aria-label="Open the Day %d diagram full size">'
                '<img src="../assets/day/%d.png" width="1200" height="800" alt="Diagram for Day %d: %s"></a>'
                '<figcaption>Day %d · tap the diagram for full size</figcaption></figure>'
                % (n, n, n, n, esc(d['topic']), n))
        for sec in d['sections']:
            lines = sec['lines']
            done_line = ''
            keep = []
            for line in lines:
                m = re.match(r'^\*\*Done:\*\*\s*(.+)$', line.strip())
                if m:
                    done_line = m.group(1)
                    continue
                keep.append(line)
            parts.append('<section class="sec" id="s%d">' % sec['num'])
            parts.append('<div class="sec-head"><span class="sec-num">%02d</span><h2>%s</h2></div>'
                         % (sec['num'], inline(sec['title'])))
            parts.append('<div class="sec-body">')
            body_html = render_blocks(keep)
            if body_html:
                parts.append(body_html)
            if done_line:
                parts.append('<p class="done"><b>Done:</b> %s</p>' % inline(done_line))
            parts.append('</div></section>')
            slot = {1: 'concept', 2: 'why', 3: 'build'}.get(sec['num'])
            for fn, caption in figures.FIGURES.get(n, {}).get(slot, []):
                parts.append('<figure class="figblock">%s<figcaption>%s</figcaption></figure>'
                             % (fn(), inline(caption)))
        if d['videos']:
            parts.append('<section class="sec" id="videos">')
            parts.append('<div class="sec-head"><span class="sec-num">07</span><h2>Videos</h2></div>')
            parts.append('<div class="sec-body">')
            for it in d['videos']:
                parts.append('<div class="video">')
                title = inline(it['title'])
                if it['url']:
                    title = '<a href="%s">%s</a>' % (esc(it['url']), title)
                parts.append('<h3>%s</h3>' % title)
                bits = []
                if it['meta']:
                    bits.append(esc(it['meta']))
                if it['stamp']:
                    bits.append('<span class="stamp">watch %s</span>' % esc(it['stamp']))
                if bits:
                    parts.append('<p class="vmeta">%s</p>' % ' · '.join(bits))
                if it['watch']:
                    parts.append('<p>%s</p>' % inline(it['watch']))
                if it['note']:
                    parts.append('<p class="note">%s</p>' % inline(it['note']))
                parts.append('</div>')
            parts.append('</div></section>')
        parts.append('<nav class="pager">')
        if prev_n:
            parts.append('<a href="%d"><span class="p-label">Previous</span><span class="p-title">Day %d · %s</span></a>'
                         % (prev_n, prev_n, inline(meta[prev_n]['topic'])))
        else:
            parts.append('<a href="../"><span class="p-label">Back to</span><span class="p-title">All days</span></a>')
        if next_n:
            parts.append('<a class="next" href="%d"><span class="p-label">Next</span><span class="p-title">Day %d · %s</span></a>'
                         % (next_n, next_n, inline(meta[next_n]['topic'])))
        else:
            parts.append('<a class="next" href="../"><span class="p-label">Back to</span><span class="p-title">All days</span></a>')
        parts.append('</nav>')
        parts.append('</article>')
        parts.append(foot('../', '../'))
        open(os.path.join(ROOT, 'day', '%d.html' % n), 'w').write('\n'.join(parts))

    # ---- index
    out = [head('AI fast path — one hour a day, seven days of AI engineering', 'A daily AI engineering path. Each day: the concept, the build, the done criteria, the interview answer, the videos and the sources.', '')]
    out.append('<section class="intro">')
    out.append('<p class="label">AI fast path · 16 Dec – 5 Jan</p>')
    out.append('<h1>Ek ghanta, roz.</h1>')
    out.append('<p class="dek">Roz ek ghanta: 15 minute padhna, 45 minute banana. Har hafte ke end pe ek cheez live jaani chahiye, warna wo seekhna nahi.</p>')
    out.append('</section>')

    out.append('<section class="week">')
    out.append('<div class="week-head"><h2>Week 1 · 16–22 Dec</h2><span class="meta">API theek se, phir PDF se jawab dene wala CLI</span></div>')
    out.append('<ul class="rows">')
    for n in days:
        d = meta[n]
        tag = '<span class="tag done">done</span>' if n in delivered else '<span class="tag">next</span>'
        out.append(
            '<li class="row"><a href="%s"><span class="num">Day %02d</span>'
            '<span class="topic">%s%s</span><span class="when">%s</span></a></li>'
            % (href_day(n), n, inline(d['topic']), tag, esc(d['date'])))
    out.append('</ul></section>')

    coming = [
        ('Week 2 · 23–29 Dec', 'embeddings, RAG, FastAPI, deploy'),
        ('Week 3 · 30 Dec – 5 Jan', 'eval, tool calling, Mezbaan'),
    ]
    out.append('<section class="week">')
    out.append('<div class="week-head"><h2>After that</h2><span class="meta">not written yet</span></div>')
    out.append('<ul class="rows">')
    for label, topic in coming:
        out.append('<li class="row coming"><div class="row-in"><span class="num">%s</span>'
                   '<span class="topic">%s<span class="tag">coming</span></span><span class="when"></span></div></li>'
                   % (esc(label.split(' · ')[0]), esc(topic)))
    out.append('</ul></section>')
    out.append(foot(''))
    open(os.path.join(ROOT, 'index.html'), 'w').write('\n'.join(out))

    print('days:', days, 'delivered:', sorted(delivered))
    for n in days:
        print(' day %d: %-46s sections=%d videos=%d' % (n, meta[n]['topic'], len(meta[n]['sections']), len(meta[n]['videos'])))


if __name__ == '__main__':
    main()
