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
import accents
import figures
from highlight import highlight_py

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


MARK_RE = re.compile('\ue000([a-z]+)\ue001(.*?)\ue002', re.S)


def inline(text, marks=()):
    for span, tone in marks:
        if span in text:
            text = text.replace(span, '\ue000%s\ue001%s\ue002' % (tone, span), 1)
    text = esc(text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = linkify(text)
    text = MARK_RE.sub(lambda m: '<mark class="hl hl-%s">%s</mark>' % (m.group(1), m.group(2)), text)
    return text


def render_blocks(lines, marks=()):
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
            out.append(render_code(lang, '\n'.join(code)))
            continue
        if re.match(r'^\s*[-*]\s+', line):
            items = []
            while i < n and re.match(r'^\s*[-*]\s+', lines[i]):
                items.append(re.sub(r'^\s*[-*]\s+', '', lines[i].rstrip()))
                i += 1
            out.append('<ul class="plain">%s</ul>' % ''.join('<li>%s</li>' % inline(x, marks) for x in items))
            continue
        if re.match(r'^\s*\d+\.\s+', line):
            items = []
            while i < n and re.match(r'^\s*\d+\.\s+', lines[i]):
                items.append(re.sub(r'^\s*\d+\.\s+', '', lines[i].rstrip()))
                i += 1
            out.append('<ol class="plain">%s</ol>' % ''.join('<li>%s</li>' % inline(x, marks) for x in items))
            continue
        para = [line]
        i += 1
        while i < n and lines[i].strip() and not re.match(r'^\s*([-*]|\d+\.)\s+', lines[i]) and not lines[i].lstrip().startswith('```'):
            para.append(lines[i].rstrip())
            i += 1
        out.append('<p>%s</p>' % inline(' '.join(x.strip() for x in para), marks))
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


# ---------------------------------------------------------------- tables
# Restatements of rows that the day's own text already sets out. No new facts.

TABLES = {
    4: ('Retry or not', ['Error', 'Whose', 'What to do'], [
        ['400 family: invalid_request, authentication, parameter_unknown', 'Yours', 'Read the message. Do not retry.'],
        ['429: rate_limit_exceeded, quota_exceeded', 'A limit', 'Retry with backoff + jitter, max 3-4 tries.'],
        ['5xx: api_error, service_unavailable', 'Theirs', 'Retry with backoff + jitter, max 3-4 tries.'],
    ]),
    5: ('The three numbers', ['Parameter', 'Value', 'Why'], [
        ['Chunk size', '800 characters', 'A chunk is a page worth of text.'],
        ['Step', '600 characters', '800 minus the 200 overlap.'],
        ['Overlap', '200 characters', 'A sentence at the edge survives.'],
    ]),
    6: ('What the answer looks like', ['Case', 'What comes back', 'found'], [
        ['The answer is in the top 3 chunks', 'The answer, plus the pages used', 'true'],
        ['The answer is not in the context', '"document me nahi hai"', 'false'],
    ]),
    7: ('What the README has to carry', ['Part', 'What goes in it'], [
        ['Title and one line', 'What the project is'],
        ['Install and run', 'The commands, copy-paste ready'],
        ['Sample output', 'A screenshot or pasted output'],
        ['Known limits', 'Scanned PDF, weak scoring, free tier rate limit'],
        ['Dependencies and env', 'Pinned versions, .env.example'],
    ]),
}

SECTIONS = {1: 'Concept', 2: 'Kyun', 3: 'Build', 4: 'Interview answer', 5: 'Python drill', 6: 'Sources'}


def table_html(spec):
    caption, head, rows = spec
    out = ['<div class="tablewrap"><table class="cmp"><caption>%s</caption><thead><tr>' % esc(caption)]
    out += ['<th scope="col">%s</th>' % inline(h) for h in head]
    out.append('</tr></thead><tbody>')
    for r in rows:
        out.append('<tr>' + ''.join('<td>%s</td>' % inline(c) for c in r) + '</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


# ---------------------------------------------------------------- shell

def shell(title, desc, body, active=None, toc=None, progress=None, base=''):
    """Sidebar + article + table of contents."""
    side = ['<aside class="side" id="side" aria-label="Days">',
            '<p class="side-label">Week 1 · 16–22 Dec</p>', '<nav class="side-nav">']
    for n in ALL_DAYS:
        cur = ' is-current' if n == active else ''
        done = ' is-done' if n in DELIVERED else ''
        side.append('<a class="side-item%s%s" href="/day/%d"><span class="side-n">%02d</span>'
                    '<span class="side-t">%s</span></a>' % (cur, done, n, n, inline(TOPICS[n])))
    side.append('</nav>')
    side.append('<div class="side-progress"><div class="side-bar"><i style="width:%d%%"></i></div>'
                '<p>%d of %d done</p></div>' % (round(100 * len(DELIVERED) / len(ALL_DAYS)), len(DELIVERED), len(ALL_DAYS)))
    side.append('</aside>')

    toc_desktop = ''
    toc_mobile = ''
    if toc:
        items = ''.join('<a class="toc-link" href="#%s">%s</a>' % (i, esc(t)) for i, t in toc)
        toc_desktop = ('<nav class="toc" aria-label="On this page"><p class="toc-label">On this page</p>%s</nav>' % items)
        toc_mobile = ('<details class="toc-m"><summary>On this page</summary><div class="toc-m-body">%s</div></details>' % items)

    prog = ''
    if progress:
        prog = '<span class="top-prog">%s</span>' % esc(progress)

    body = body.replace('<!--TOCM-->', toc_mobile)
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0B0C0C">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<link rel="preload" href="{base}assets/fonts/source-sans-3-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/site.css?v=4">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230B0C0C'/%3E%3Cpath d='M8 22 L16 9 L24 22' stroke='%232FD3AC' stroke-width='2.4' fill='none'/%3E%3C/svg%3E">
</head>
<body>
<header class="top">
  <div class="top-in">
    <button class="menu" id="menu" aria-expanded="false" aria-controls="side" aria-label="Days menu">
      <span></span><span></span><span></span>
    </button>
    <a class="wordmark" href="/">AI fast path <span>· week 1</span></a>
    {prog}
    <nav class="top-nav"><a href="/">All days</a></nav>
  </div>
</header>
<div class="shell">
  {side}
  <main class="main">
    <article class="article">
      {body}
    </article>
  </main>
  {toc_desktop}
</div>
<div class="scrim" id="scrim" hidden></div>
<footer>
  <div class="wrap foot">
    <span>AI fast path · one hour a day · 16 Dec – 5 Jan</span>
    <span><a href="/">All days</a></span>
  </div>
</footer>
<script src="{base}assets/site.js?v=4"></script>
</body>
</html>
""".format(title=esc(title), desc=esc(desc), base=base, side=''.join(side), body=body,
           toc_mobile=toc_mobile, toc_desktop=toc_desktop, prog=prog)
# ---------------------------------------------------------------- build

ALL_DAYS = []
DELIVERED = set()
TOPICS = {}


def render_code(lang, code):
    body = highlight_py(code) if lang in ('python', 'py') else esc(code)
    name = CODE_NAMES.get(lang, lang or 'text')
    return ('<div class="code"><div class="code-bar"><span class="code-name">%s</span>'
            '<span class="code-lang">%s</span><button class="copy" type="button">Copy</button></div>'
            '<pre><code>%s</code></pre></div>' % (esc(name), esc(lang or 'text'), body))


CODE_NAMES = {}


def main():
    global ALL_DAYS, DELIVERED, TOPICS, CODE_NAMES
    src = sys.argv[1] if len(sys.argv) > 1 else '/tmp/updates.json'
    updates = json.load(open(src))['updates']

    plans, videos = {}, {}
    for u in updates:
        body = u['body']
        if re.match(r'^## Day \d+:', body):
            n = int(re.match(r'^## Day (\d+):', body).group(1))
            plans[n] = body
        elif re.match(r'^## Day \d+\s*·', body):
            n = int(re.match(r'^## Day (\d+)\s*·', body).group(1))
            videos[n] = body
        for m in re.finditer(r'Day (\d+) delivered', body):
            DELIVERED.add(int(m.group(1)))

    days = sorted(plans)
    ALL_DAYS = days
    meta = {}
    for n in days:
        pdate, sections = parse_plan(plans[n])
        vdate, topic, items = parse_videos(videos[n]) if n in videos else (pdate, '', [])
        meta[n] = {'date': pdate or vdate, 'topic': topic, 'sections': sections, 'videos': items}
        TOPICS[n] = topic
        for sec in sections:
            for line in sec['lines']:
                m = re.search(r'`([\w.-]+\.py)`', line)
                if m and sec['num'] == 3:
                    CODE_NAMES.setdefault('python', m.group(1))
                    break

    # per day code file name, from that day's build section
    file_names = {}
    for n in days:
        for sec in meta[n]['sections']:
            if sec['num'] != 3:
                continue
            for line in sec['lines']:
                m = re.search(r'`([\w.-]+\.py)`', line)
                if m:
                    file_names[n] = m.group(1)
                    break

    for idx, n in enumerate(days):
        d = meta[n]
        prev_n = days[idx - 1] if idx > 0 else None
        next_n = days[idx + 1] if idx + 1 < len(days) else None
        CODE_NAMES['python'] = file_names.get(n, 'code.py')
        day_text = ' '.join(' '.join(l for l in sec['lines']) for sec in d['sections'])
        marks = accents.marks_for(n, day_text)
        gone = accents.missing(n, day_text)
        if gone:
            print('  day %d: highlight span not found: %r' % (n, gone), file=sys.stderr)

        parts = []
        parts.append('<p class="label">AI fast path · Day %d</p>' % n)
        parts.append('<h1>%s</h1>' % inline(d['topic']))
        parts.append('<p class="meta">%s · week 1 · %s</p>' % (
            esc(d['date']), 'delivered' if n in DELIVERED else 'scheduled'))
        hero = accents.HERO.get(n)
        if hero:
            parts.append('<p class="hero-line"><mark class="hl hl-teal">%s</mark></p>' % inline(hero))
        parts.append('<!--TOCM-->')
        img = os.path.join(ROOT, 'assets', 'day', '%d.png' % n)
        if os.path.exists(img):
            parts.append(
                '<figure class="figure"><a href="/assets/day/%d.png" aria-label="Open the Day %d diagram full size">'
                '<img src="/assets/day/%d.png" width="1200" height="800" alt="Diagram for Day %d: %s"></a>'
                '<figcaption>Day %d · open the diagram full size</figcaption></figure>'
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
            body_html = render_blocks(keep, marks)
            parts.append('<section class="sec tone-%d" id="s%d">' % ((sec['num'] - 1) % 3 + 1, sec['num']))
            parts.append('<h2 class="sec-h"><span class="sec-num">%02d</span><span>%s</span>'
                         '<a class="anchor" href="#s%d" aria-label="Link to this section">#</a></h2>'
                         % (sec['num'], inline(sec['title']), sec['num']))
            cls = 'sec-body interview' if sec['num'] == 4 else 'sec-body'
            parts.append('<div class="%s">' % cls)
            if sec['num'] == 4:
                parts.append('<p class="box-label">The takeaway</p>')
            parts.append(body_html)
            if done_line:
                parts.append('<div class="callout done"><span class="box-label">Done when</span><p>%s</p></div>' % inline(done_line, marks))
            parts.append('</div></section>')

            slot = {1: 'concept', 2: 'why', 3: 'build'}.get(sec['num'])
            for fn, caption in figures.FIGURES.get(n, {}).get(slot, []):
                parts.append('<figure class="figblock">%s<figcaption>%s</figcaption></figure>' % (fn(), inline(caption)))
            if sec['num'] == 3 and n in TABLES:
                parts.append(table_html(TABLES[n]))

        if d['videos']:
            parts.append('<section class="sec" id="videos">')
            parts.append('<h2 class="sec-h"><span class="sec-num">07</span><span>Videos</span>'
                         '<a class="anchor" href="#videos" aria-label="Link to this section">#</a></h2>')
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
                    parts.append('<div class="callout note"><span class="box-label">Note</span><p>%s</p></div>' % inline(it['note']))
                parts.append('</div>')
            parts.append('</div></section>')

        parts.append('<nav class="pager" aria-label="Day navigation">')
        if prev_n:
            parts.append('<a class="pg prev" href="/day/%d"><span class="pg-label">Previous</span>'
                         '<span class="pg-title"><span class="pg-n">Day %02d</span> %s</span></a>'
                         % (prev_n, prev_n, inline(meta[prev_n]['topic'])))
        if next_n:
            parts.append('<a class="pg next" href="/day/%d"><span class="pg-label">Next</span>'
                         '<span class="pg-title"><span class="pg-n">Day %02d</span> %s</span></a>'
                         % (next_n, next_n, inline(meta[next_n]['topic'])))
        parts.append('</nav>')

        toc = [('s%d' % s['num'], SECTIONS.get(s['num'], s['title'])) for s in d['sections']]
        if d['videos']:
            toc.append(('videos', 'Videos'))
        html_out = shell('Day %d · %s — AI fast path' % (n, d['topic']),
                         'Day %d of the AI fast path: %s.' % (n, d['topic']),
                         '\n'.join(parts), active=n, toc=toc, base='/',
                         progress='%d of %d done' % (len(DELIVERED), len(days)))
        open(os.path.join(ROOT, 'day', '%d.html' % n), 'w').write(html_out)

    # ---- index
    out = []
    out.append('<section class="intro">')
    out.append('<p class="label">AI fast path · 16 Dec – 5 Jan</p>')
    out.append('<h1>Ek ghanta, roz.</h1>')
    out.append('<p class="dek">Roz ek ghanta: 15 minute padhna, 45 minute banana. Har hafte ke end pe ek cheez live jaani chahiye, warna wo seekhna nahi.</p>')
    out.append('<div class="progress-row"><div class="side-bar"><i style="width:%d%%"></i></div>'
               '<span>%d of %d done</span></div>' % (round(100 * len(DELIVERED) / len(days)), len(DELIVERED), len(days)))
    out.append('</section>')
    out.append('<section class="week">')
    out.append('<div class="week-head"><h2>Week 1 · 16–22 Dec</h2><span class="meta">API theek se, phir PDF se jawab dene wala CLI</span></div>')
    out.append('<ul class="rows">')
    for n in days:
        d = meta[n]
        tag = '<span class="tag done">done</span>' if n in DELIVERED else '<span class="tag">next</span>'
        out.append('<li class="row"><a href="/day/%d"><span class="num">Day %02d</span>'
                   '<span class="topic">%s%s</span><span class="when">%s</span></a></li>'
                   % (n, n, inline(d['topic']), tag, esc(d['date'])))
    out.append('</ul></section>')
    out.append('<section class="week">')
    out.append('<div class="week-head"><h2>After that</h2><span class="meta">not written yet</span></div>')
    out.append('<ul class="rows">')
    for label, topic in [('Week 2', 'embeddings, RAG, FastAPI, deploy · 23–29 Dec'),
                         ('Week 3', 'eval, tool calling, Mezbaan · 30 Dec – 5 Jan')]:
        out.append('<li class="row coming"><div class="row-in"><span class="num">%s</span>'
                   '<span class="topic">%s<span class="tag">coming</span></span><span class="when"></span></div></li>'
                   % (esc(label), esc(topic)))
    out.append('</ul></section>')
    index = shell('AI fast path — one hour a day, seven days of AI engineering',
                  'A daily AI engineering path. Each day: the concept, the build, the done criteria, the interview answer, the videos and the sources.',
                  '\n'.join(out), active=None, toc=None, progress=None, base='/')
    open(os.path.join(ROOT, 'index.html'), 'w').write(index)

    print('days:', days, 'delivered:', sorted(DELIVERED))
    for n in days:
        print(' day %d: %-46s sections=%d videos=%d' % (n, meta[n]['topic'], len(meta[n]['sections']), len(meta[n]['videos'])))


if __name__ == '__main__':
    main()
