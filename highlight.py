# -*- coding: utf-8 -*-
"""Tiny Python syntax highlighter. Runs at build time, so the page ships plain
HTML and needs no JavaScript to colour code."""
import html
import re

KW = {
    'import', 'from', 'as', 'def', 'class', 'return', 'if', 'elif', 'else', 'for', 'in', 'while',
    'try', 'except', 'finally', 'raise', 'with', 'lambda', 'pass', 'break', 'continue', 'and',
    'or', 'not', 'is', 'None', 'True', 'False', 'yield', 'assert', 'global', 'del', 'async', 'await',
}
BUILTIN = {'print', 'len', 'range', 'open', 'str', 'int', 'float', 'list', 'dict', 'set', 'tuple', 'sorted', 'enumerate', 'zip', 'isinstance', 'getattr'}

TOKEN = re.compile(r"""
    (?P<comment>\#[^\n]*)
  | (?P<string>[rbfu]{0,2}(?:'''[\s\S]*?'''|\"\"\"[\s\S]*?\"\"\"|'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"))
  | (?P<decorator>@[A-Za-z_][\w.]*)
  | (?P<number>\b\d+(?:\.\d+)?\b)
  | (?P<word>[A-Za-z_]\w*)
""", re.VERBOSE)


def _wrap(cls, text):
    return '<span class="tok-%s">%s</span>' % (cls, html.escape(text, quote=False))


def highlight_py(code):
    out = []
    pos = 0
    for m in TOKEN.finditer(code):
        if m.start() > pos:
            out.append(html.escape(code[pos:m.start()], quote=False))
        kind = m.lastgroup
        text = m.group(0)
        if kind == 'comment':
            out.append(_wrap('c', text))
        elif kind == 'string':
            out.append(_wrap('s', text))
        elif kind == 'decorator':
            out.append(_wrap('d', text))
        elif kind == 'number':
            out.append(_wrap('n', text))
        else:
            nxt = code[m.end():m.end() + 1]
            if text in KW:
                out.append(_wrap('k', text))
            elif text in BUILTIN:
                out.append(_wrap('b', text))
            elif nxt == '(':
                out.append(_wrap('f', text))
            elif text[:1].isupper():
                out.append(_wrap('t', text))
            else:
                out.append(html.escape(text, quote=False))
        pos = m.end()
    out.append(html.escape(code[pos:], quote=False))
    return ''.join(out)
