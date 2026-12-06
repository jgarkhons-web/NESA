#!/usr/bin/env python3
"""Flat recolour of an SVG. mono.py in.svg out.svg '#000000' [--keep-bg]
Every fill / stroke / stop-color (attribute or inline style) that is not 'none' becomes COLOR; gradient definitions
are removed (url(#...) references become COLOR); an element with id="bg" is dropped unless --keep-bg."""
import re, sys
inp, out, color = sys.argv[1], sys.argv[2], sys.argv[3]
keep_bg = '--keep-bg' in sys.argv
s = open(inp, encoding='utf-8').read()
if not keep_bg:
    s = re.sub(r'<(rect|path|circle)\b[^>]*\bid="bg"[^>]*/>', '', s)
    s = re.sub(r'<(rect|path|circle)\b[^>]*\bid="bg"[^>]*>.*?</\1>', '', s, flags=re.S)
s = re.sub(r'<(linearGradient|radialGradient)\b.*?</\1>', '', s, flags=re.S)
def repl_attr(m):
    name, val = m.group(1), m.group(2)
    return m.group(0) if val.strip() == 'none' else f'{name}="{color}"'
s = re.sub(r'\b(fill|stroke|stop-color)="([^"]*)"', repl_attr, s)
def repl_style(m):
    name, val = m.group(1), m.group(2)
    return m.group(0) if val.strip() == 'none' else f'{name}:{color}'
s = re.sub(r'\b(fill|stroke|stop-color)\s*:\s*([^;"}]+)', repl_style, s)
s = re.sub(r'<defs>\s*</defs>', '', s)
open(out, 'w', encoding='utf-8').write(s)
print('wrote', out)
