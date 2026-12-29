"""Counts the App Store text in app/APP_STORE.md against Apple's limits.   python3 tools/store-text.py"""
import os, re
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app', 'APP_STORE.md')).read()
one = lambda k: re.search(r'\*\*' + k + r'\*\*[^\n]*?`([^`]+)`' if k != 'Keywords' else r'\*\*Keywords\*\*[^\n]*\n`([^`]+)`', s).group(1)
def quote(head):
    t = s[s.index(head):]; t = t[t.index('\n>') + 1:]; o = []
    for l in t.split('\n'):
        if not l.startswith('>'): break
        o.append(l[2:])
    return '\n'.join(o).strip()
for k, v, n in [('Name', one('Name'), 30), ('Subtitle', one('Subtitle'), 30), ('Keywords', one('Keywords'), 100), ('Promotional text', quote('**Promotional text**'), 170), ('Description', quote('**Description**'), 4000), ("What's New", quote("## What's New in 2.0"), 4000), ('Review notes', quote('## Review notes'), 4000)]:
    print(f'{k:18}{len(v):5} / {n}  {"ok" if len(v) <= n else "TOO LONG"}')
