# -*- coding: utf-8 -*-
"""Inline SVG figures for the lesson pages.

Drawn from each day's own text: no invented numbers, no decoration. Same
language as the hero diagrams: dark ground, one teal accent, large labels.
The viewBox is phone-width on purpose, so the labels stay readable on a 390px
screen instead of shrinking to nothing.
"""
import html

W = 460
PAD = 16
BG = '#151616'
LINE = '#2E3230'
INK = '#F1F2F0'
MUTED = '#A9ADAB'
TEAL = '#2FD3AC'
TEAL_FILL = '#12211D'
MONO = "'JetBrains Mono', ui-monospace, monospace"
SANS = "'Source Sans 3', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"

T = 20      # card title size
B = 15.5    # card body size
LH = 21     # body line height
MONO_S = 11.5


def esc(s):
    return html.escape(s, quote=True)


def svg(height, body):
    return ('<svg class="fig" viewBox="0 0 %d %d" role="img" xmlns="http://www.w3.org/2000/svg">'
            '%s</svg>' % (W, height, body))


DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="%s"/></marker></defs>' % TEAL)


def label(x, y, text, color=TEAL, size=MONO_S, anchor='start'):
    return ('<text x="%d" y="%d" font-family="%s" font-size="%s" font-weight="500" '
            'letter-spacing="1.4" text-anchor="%s" fill="%s">%s</text>'
            % (x, y, MONO, size, anchor, color, esc(text.upper())))


def note(x, y, text, color=MUTED, size=13, anchor='start'):
    return ('<text x="%d" y="%d" font-family="%s" font-size="%s" text-anchor="%s" fill="%s">%s</text>'
            % (x, y, SANS, size, anchor, color, esc(text)))


def arrow(x1, y1, x2, y2, dash=False):
    d = ' stroke-dasharray="4 5"' if dash else ''
    return ('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2"%s '
            'marker-end="url(#ah)"/>' % (x1, y1, x2, y2, TEAL, d))


def down(x, y1, y2):
    return arrow(x, y1, x, y2)


def bar(x, y, w, h, filled=1.0):
    out = ['<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="#232626"/>' % (x, y, w, h, h / 2)]
    if filled > 0:
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s"/>'
                   % (x, y, max(4, int(w * filled)), h, h / 2, TEAL))
    return ''.join(out)


def card(y, title, lines, accent=False, x=PAD, w=None, sub=None):
    """Draws a card and returns (svg, next_y)."""
    w = w or (W - 2 * PAD)
    inner = 30 + len(lines) * LH + (18 if sub else 0) + 14
    h = inner + 20
    fill = TEAL_FILL if accent else BG
    stroke = TEAL if accent else LINE
    out = ['<rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s" stroke="%s"/>'
           % (x, y, w, h, fill, stroke)]
    out.append('<rect x="%d" y="%d" width="3" height="%d" rx="1.5" fill="%s"/>' % (x + 1, y + 12, h - 24, TEAL))
    ty = y + 30
    out.append('<text x="%d" y="%d" font-family="%s" font-size="%d" font-weight="600" fill="%s">%s</text>'
               % (x + 16, ty, SANS, T, TEAL if accent else INK, esc(title)))
    for ln in lines:
        ty += LH
        out.append('<text x="%d" y="%d" font-family="%s" font-size="%s" fill="%s">%s</text>'
                   % (x + 16, ty, SANS, B, MUTED, esc(ln)))
    if sub:
        ty += 22
        out.append('<text x="%d" y="%d" font-family="%s" font-size="%s" fill="%s">%s</text>'
                   % (x + 16, ty, MONO, 11, '#6E7370', esc(sub)))
    return ''.join(out), y + h


def stack(items, gap=20, start=30, numbered=True):
    """Vertical stack of cards with arrows between them."""
    parts = [DEFS]
    y = start
    for i, (title, lines, accent) in enumerate(items):
        s, y2 = card(y, title, lines, accent)
        parts.append(s)
        if numbered:
            parts.append('<text x="%d" y="%d" font-family="%s" font-size="10.5" text-anchor="end" fill="#6E7370">%02d</text>'
                         % (W - PAD - 12, y + 22, MONO, i + 1))
        if i < len(items) - 1:
            parts.append(down(W // 2, y2, y2 + gap - 4))
        y = y2 + gap
    return svg(y + 4, ''.join(parts)), y


# ---------------------------------------------------------------- day 1

def day1_flow():
    body, _ = stack([
        ('Your text', ['What you type is the input.'], False),
        ('Tokens', ['Text is cut into tokens.', '1 token is about 4 characters.'], False),
        ('One request', ['Model name + input.', 'Every call starts fresh.'], False),
        ('Output + usage', ['Output text, plus the input', 'and output token counts.'], False),
        ('Bill', ['Input tokens and output tokens', 'are billed at different rates.'], False),
    ])
    return body


def day1_memory():
    parts = [DEFS, label(PAD, 14, 'two calls, two meters')]
    s, y = card(30, 'Call 1', ['Input: your question', 'Output: an answer', '', 'The model does not remember', 'your name.'])
    parts.append(s)
    s, y = card(y + 16, 'Call 2', ['Input: only the new question', 'Output: an answer', '', 'Nothing from the last call', 'comes along.'])
    parts.append(s)
    parts.append(down(W // 2, y, y + 18))
    s, y = card(y + 20, 'Want memory? You send it.',
                ['Put the history in the input, or reuse', 'the provider session id. A bigger input', 'means more input tokens.'], accent=True)
    parts.append(s)
    return svg(y + 6, ''.join(parts))


# ---------------------------------------------------------------- day 2

def day2_call():
    parts = [DEFS, label(PAD, 14, 'two things in one call')]
    s, y = card(30, 'system_instruction', ['Who you are, the tone, what never', 'to do. A brief, not a question.'])
    parts.append(s)
    s, y = card(y + 14, 'input', ["Today's task, i.e. the user question.", 'It changes on every call.'])
    parts.append(s)
    parts.append(down(W // 2, y, y + 18))
    s, y = card(y + 20, 'one request', ['The model sees both at once:', 'brief first, task after.', '', 'One model, two system prompts,', 'two different products.'], accent=True)
    parts.append(s)
    parts.append(down(W // 2, y, y + 18))
    s, y = card(y + 20, 'the answer', ['It stays inside the brief, or the', 'brief is wrong.'])
    parts.append(s)
    return svg(y + 6, ''.join(parts))


def day2_levels():
    parts = [DEFS, label(PAD, 14, 'what the thinking level changes')]
    y = 40
    for name, fill, word in [('low', 0.28, 'short thinking'), ('medium', 0.55, 'medium thinking'), ('high', 0.82, 'long thinking')]:
        parts.append('<text x="%d" y="%d" font-family="%s" font-size="15" font-weight="600" fill="%s">%s</text>'
                     % (PAD, y + 12, SANS, INK, name))
        parts.append(bar(PAD + 78, y + 2, 190, 10, fill))
        parts.append(note(PAD + 282, y + 12, word, MUTED, 12.5))
        y += 38
    parts.append(note(PAD, y + 2, '+ xhigh on neon and hydrogen', '#6E7370', 12))
    s, y = card(y + 22, 'Two things move together',
                ['More thinking means more latency.', 'Thinking tokens are billed at the', 'output rate.'], accent=True)
    parts.append(s)
    return svg(y + 6, ''.join(parts))


# ---------------------------------------------------------------- day 3

def day3_gate():
    parts = [DEFS, label(PAD, 14, 'a schema, then a gate')]
    s, y = card(30, 'Request', ['The schema is sent, the model', 'writes in that shape.'])
    parts.append(s)
    parts.append(down(W // 2, y, y + 18))
    s, y = card(y + 20, 'Text comes back', ['Still text, not an object.'])
    parts.append(s)
    parts.append(down(W // 2, y, y + 18))
    s, y = card(y + 20, 'model_validate_json()', ['Pydantic checks shape, types,', 'missing fields.'], accent=True)
    parts.append(s)
    parts.append(down(W // 2, y, y + 18))
    s, y = card(y + 20, 'Valid', ['A typed object. Code can read', 'fields now.'], accent=True)
    parts.append(s)
    s, y = card(y + 12, 'Invalid', ['One retry, with the validation', 'error back in the prompt.'])
    parts.append(s)
    parts.append(note(PAD, y + 22, 'One retry only. If it fails again,', MUTED, 12.5))
    parts.append(note(PAD, y + 38, 'show the error, do not hide it.', MUTED, 12.5))
    return svg(y + 48, ''.join(parts))


def day3_prompt_vs_schema():
    parts = [DEFS, label(PAD, 14, 'two ways')]
    s, y = card(30, '"Answer in JSON"',
                ['Sometimes a markdown fence,', 'sometimes a renamed field,', 'sometimes a missing comma.', '', 'The code gets broken JSON.'])
    parts.append(s)
    s, y = card(y + 14, 'Give a schema',
                ['The API generates the output in', 'that shape. Still validate: never', 'drop the gate.'], accent=True)
    parts.append(s)
    parts.append(down(W // 2, y, y + 18))
    s, y = card(y + 20, 'model_validate_json()',
                ['Both paths meet here. The schema', 'path breaks less often.'])
    parts.append(s)
    return svg(y + 6, ''.join(parts))


# ---------------------------------------------------------------- day 4

def day4_backoff():
    parts = [DEFS, label(PAD, 14, 'how the retry wait grows')]
    s, y = card(30, '429 or 5xx', ['Their fault or a limit, so a retry', 'makes sense.'])
    parts.append(s)
    y += 26
    for name, formula, fill in [('attempt 1', '2^0 + jitter', 0.18), ('attempt 2', '2^1 + jitter', 0.34),
                                ('attempt 3', '2^2 + jitter', 0.58), ('attempt 4', '2^3 + jitter', 0.86)]:
        parts.append('<text x="%d" y="%d" font-family="%s" font-size="12" fill="%s">%s</text>' % (PAD, y + 10, MONO, MUTED, name))
        parts.append(bar(PAD + 86, y + 1, 170, 10, fill))
        parts.append(note(PAD + 268, y + 11, formula, MUTED, 12))
        y += 34
    parts.append(note(PAD, y + 8, 'Max 3-4 tries, then a clear message,', MUTED, 12.5))
    parts.append(note(PAD, y + 24, 'not a traceback.', MUTED, 12.5))
    return svg(y + 34, ''.join(parts))


def day4_split():
    parts = [DEFS, label(PAD, 14, 'retry or not')]
    s, y = card(30, 'Your mistake',
                ['400 family: invalid_request,', 'authentication, parameter_unknown.', '', 'Read the message. Do not retry.'])
    parts.append(s)
    s, y = card(y + 14, 'Their fault or a limit',
                ['429: rate_limit_exceeded,', 'quota_exceeded.', '5xx: api_error, service_unavailable.', '', 'Retry: backoff plus jitter.'], accent=True)
    parts.append(s)
    s, y = card(y + 14, 'Streaming',
                ['stream=True: the answer arrives in', 'pieces as step.delta events.', 'An error event can arrive mid-stream.'])
    parts.append(s)
    return svg(y + 6, ''.join(parts))


# ---------------------------------------------------------------- day 5

def day5_chunks():
    parts = [DEFS, label(PAD, 14, 'page to chunks')]
    s, y = card(30, 'One page of text', ['extract_text() gives one stream,', 'line breaks anywhere.'])
    parts.append(s)
    y += 22
    w = W - 2 * PAD
    parts.append('<rect x="%d" y="%d" width="%d" height="30" rx="6" fill="#232626"/>' % (PAD, y, w))
    parts.append('<rect x="%d" y="%d" width="%d" height="30" rx="6" fill="%s" opacity="0.5"/>' % (PAD, y, 210, TEAL))
    parts.append(note(PAD + 10, y + 20, 'chunk 1 · 800 characters', '#0B0C0C', 12.5))
    y2 = y + 38
    parts.append('<rect x="%d" y="%d" width="%d" height="30" rx="6" fill="#232626"/>' % (PAD, y2, w))
    parts.append('<rect x="%d" y="%d" width="%d" height="30" rx="6" fill="%s" opacity="0.5"/>' % (PAD + 150, y2, 210, TEAL))
    parts.append(note(PAD + 160, y2 + 20, 'chunk 2 · 800 characters', '#0B0C0C', 12.5))
    parts.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.5" stroke-dasharray="3 4"/>'
                 % (PAD + 150, y - 6, PAD + 150, y2 + 34, TEAL))
    parts.append(note(PAD + 156, y2 + 50, '200 overlap', TEAL, 12))
    parts.append(note(PAD, y2 + 78, 'Step 600 characters: an 800 chunk, a 200', MUTED, 12.5))
    parts.append(note(PAD, y2 + 94, 'overlap, page number in every chunk.', MUTED, 12.5))
    return svg(y2 + 112, ''.join(parts))


def day5_overlap():
    parts = [DEFS, label(PAD, 14, 'overlap saves the sentence')]
    s, y = card(30, 'Without overlap',
                ['A sentence gets cut at the edge.', 'Half in chunk 1, half in chunk 2:', 'retrieval misses it.'])
    parts.append(s)
    s, y = card(y + 14, 'With overlap',
                ['Chunk 2 starts 200 characters back.', 'The whole sentence stays inside', 'at least one chunk.'], accent=True)
    parts.append(s)
    parts.append(note(PAD, y + 22, 'That is why the chunk is 800 and', MUTED, 12.5))
    parts.append(note(PAD, y + 38, 'the step is 600.', MUTED, 12.5))
    return svg(y + 48, ''.join(parts))


# ---------------------------------------------------------------- day 6

def day6_pipeline():
    body, _ = stack([
        ('Question', ['Lowercase it, strip punctuation,', 'split into words.'], False),
        ('Score every chunk', ['Score = how many query words it', 'contains. A tie goes to the', 'shorter chunk.'], False),
        ('Top 3 chunks', ['Sent with their page numbers.', 'Nothing else goes in the prompt.'], False),
        ('The answer', ['Built only from those chunks.', 'Pages list, and found true/false.'], True),
    ])
    return body


def day6_found():
    parts = [DEFS, label(PAD, 14, 'what found means')]
    s, y = card(30, 'In the context', ['The answer comes from context.', 'pages: [the page numbers]', 'found: true'])
    parts.append(s)
    s, y = card(y + 14, 'Not in the context', ['"not in the document"', 'pages: []', 'found: false'], accent=True)
    parts.append(s)
    parts.append(note(PAD, y + 22, 'The second path is what makes the', MUTED, 12.5))
    parts.append(note(PAD, y + 38, 'system trustworthy: saying', MUTED, 12.5))
    parts.append(note(PAD, y + 54, '"I do not know" is allowed.', MUTED, 12.5))
    return svg(y + 64, ''.join(parts))


# ---------------------------------------------------------------- day 7

def day7_stranger():
    body, _ = stack([
        ('git clone', ['A fresh folder, not your laptop.'], False),
        ('README follow', ['Install and run from the README alone.'], False),
        ('It runs', ['Done. If it does not run, the', 'README is wrong, not the code.'], True),
    ])
    return body


def day7_readme():
    parts = [DEFS, label(PAD, 14, 'the README sections')]
    rows = ['One line: what this is', 'Install and run commands', 'Sample output or a screenshot',
            'Known limits: scanned PDF, weak', 'scoring, free tier rate limit']
    y = 32
    for i, r in enumerate(rows):
        last = i == len(rows) - 1
        h = 34 if r.startswith('Known limits') and not last else 44
        parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="%s" stroke="%s"/>'
                     % (PAD, y, W - 2 * PAD, h, BG, LINE))
        parts.append('<rect x="%d" y="%d" width="3" height="%d" rx="1.5" fill="%s"/>' % (PAD + 1, y + 10, h - 20, TEAL))
        parts.append(note(PAD + 18, y + (h // 2) + 5, r, INK, 14))
        y += h + 8
    parts.append(note(PAD, y + 14, 'Pinned dependencies and an .env.example', MUTED, 12.5))
    parts.append(note(PAD, y + 30, 'too: without them a clone will not run.', MUTED, 12.5))
    return svg(y + 40, ''.join(parts))


# ---------------------------------------------------------------- code annotations

def code_annot(title, lines, marks):
    line_h = 22
    top = 26
    box_h = top + len(lines) * line_h + 12
    parts = [DEFS, label(PAD, 14, title)]
    parts.append('<rect x="%d" y="26" width="%d" height="%d" rx="9" fill="#101111" stroke="%s"/>'
                 % (PAD, W - 2 * PAD, box_h, LINE))
    mark_map = {i: t for i, t in marks}
    y = 26 + top - 6
    for i, ln in enumerate(lines):
        y += line_h
        hot = i in mark_map
        if hot:
            parts.append('<rect x="%d" y="%d" width="3" height="18" rx="1.5" fill="%s"/>' % (PAD + 1, y - 14, TEAL))
        parts.append('<text x="%d" y="%d" font-family="%s" font-size="11.5" fill="%s" xml:space="preserve">%s</text>'
                     % (PAD + 14, y, MONO, TEAL if hot else '#B7BDBA', esc(ln)))
    ly = 26 + box_h + 22
    n = 0
    for i, txt in marks:
        n += 1
        parts.append('<circle cx="%d" cy="%d" r="8" fill="%s"/>' % (PAD + 8, ly - 4, TEAL))
        parts.append('<text x="%d" y="%d" font-family="%s" font-size="10" font-weight="600" text-anchor="middle" fill="#0B0C0C">%d</text>'
                     % (PAD + 8, ly, MONO, n))
        parts.append(note(PAD + 22, ly, txt, MUTED, 12.5))
        ly += 19
    return svg(ly + 4, ''.join(parts))


def _a1():
    return code_annot('hello.py', [
        'r = client.interactions.create(',
        '    model="gemini-4-hydrogen", input=q)',
        'print(r.output_text)',
        'print(r.usage.total_input_tokens,',
        '      r.usage.total_output_tokens)',
    ], [(1, 'This is the call: model plus input.'),
        (3, 'Usage: where the token count, and the bill, come from.')])


def _a2():
    return code_annot('ask.py', [
        'r = client.interactions.create(',
        '    model="gemini-4-hydrogen",',
        '    system_instruction=a.system,',
        '    input=a.question,',
        '    generation_config={"thinking_level": a.level,',
        '                       "max_output_tokens": 400})',
    ], [(2, 'The brief, sent with every single call.'),
        (4, 'The two knobs that cost time and money.')])


def _a3():
    return code_annot('extract.py', [
        'r = client.interactions.create(',
        '    input=f"Extract karo. Text:\\n{line}",',
        '    response_format={"type": "text",',
        '        "mime_type": "application/json",',
        '        "schema": Notice.model_json_schema()})',
        'n = Notice.model_validate_json(r.output_text)',
    ], [(4, 'The schema: this is what holds the shape.'),
        (5, 'The gate: validate before anything reads it.')])


def _a4():
    return code_annot('ask_stream.py', [
        'except errors.APIError as e:',
        '    if e.code in (429, 500, 503):',
        '        wait = 2 ** attempt + random.random()',
        '        time.sleep(wait)',
        '    else:',
        '        raise SystemExit(1)',
    ], [(1, 'Retryable: 429 and 5xx, nothing else.'),
        (2, 'Backoff plus jitter, so retries do not sync.'),
        (5, 'Not retryable: fail fast, show the message.')])


def _a5():
    return code_annot('chunk.py', [
        'part = text[i:i + 800]',
        'chunks.append({"id": cid, "page": pno,',
        '               "text": part})',
        'i += 600  # 800 ka chunk, 200 ka overlap',
    ], [(1, 'The page number travels with the text:'),
        (3, 'Step 600 with an 800 chunk: the 200 overlap.')])


def _a6():
    return code_annot('ask.py', [
        'r = client.interactions.create(',
        '    system_instruction="Sirf diye gaye',
        '        context se jawab do...",',
        '    input=f"Context:\\n{context}\\n\\nSawaal: {q}",',
        '    response_format={"type": "text",',
        '        "schema": Ans.model_json_schema()})',
    ], [(1, 'The refusal rule: answer only from this context.'),
        (4, 'The schema forces answer, pages and found.')])


FIGURES = {
    1: {'concept': [(day1_flow, 'Inside one call: text becomes tokens, and tokens become the bill.')],
        'why': [(day1_memory, 'Two calls, two meters. The lower card is what memory costs you.')],
        'build': [(_a1, 'The two lines that matter: the call, and the usage you pay for.')]},
    2: {'concept': [(day2_call, "How the brief and today's task travel into a single request."),
                    (day2_levels, 'Thinking level moves latency and thinking tokens together.')],
        'build': [(_a2, 'Where the brief and the two knobs sit in the call.')]},
    3: {'concept': [(day3_gate, 'The gate: schema in, validate out, one retry with the error.')],
        'why': [(day3_prompt_vs_schema, 'Why the schema path breaks less often than asking for JSON.')],
        'build': [(_a3, 'The schema line and the validation line.')]},
    4: {'concept': [(day4_split, 'Which errors are worth retrying, and which are not.')],
        'why': [(day4_backoff, 'Backoff grows with each attempt; jitter keeps retries from syncing.')],
        'build': [(_a4, 'Three lines decide it: the check, the wait, the fail-fast.')]},
    5: {'concept': [(day5_chunks, '800-character chunks, a 600 step, and the 200 overlap between them.'),
                    (day5_overlap, 'What overlap buys you at the edge of a chunk.')],
        'build': [(_a5, 'Page number in, overlap out.')]},
    6: {'concept': [(day6_pipeline, 'Question to cited answer, and where the model is allowed to look.')],
        'why': [(day6_found, 'The refusal path is the feature.')],
        'build': [(_a6, 'The refusal rule and the schema that forces found.')]},
    7: {'concept': [(day7_stranger, 'The only test that counts: a stranger clones and runs it.')],
        'build': [(day7_readme, 'The four sections a reviewer looks for, in order.')]},
}
