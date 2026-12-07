"""Create strict Cangjie 3 aliases for characters already present in Cangjie 5.

Source: cangjie-system/rime-cangjie-integrated, cangjie.3-base.dict.yaml
MIT notice: copyright (c) 2018 朱邦復（發明）、RIME 倉頡輸入法集成（收集整理及修訂）
https://github.com/cangjie-system/rime-cangjie-integrated/blob/master/LICENSE
The input is a public code table, not a user's private dictionary.
"""
from pathlib import Path
from collections import defaultdict
import json
import re
import sys
import unicodedata


def han(c):
    return len(c) == 1 and unicodedata.name(c, '').startswith(('CJK UNIFIED IDEOGRAPH', 'CJK COMPATIBILITY IDEOGRAPH'))


def valid(code):
    return bool(re.fullmatch(r'[a-y]{1,5}', code)) and not code.startswith('yyy')


def lua(text):
    if text.isascii():
        return '"' + text + '"'
    return '"' + ''.join(f'\\{b:03}' for b in text.encode('utf-8')) + '"'


root, third, hk_file, output = map(Path, sys.argv[1:])
five = defaultdict(set)
for line in (root / 'cangjie5.dict.yaml').read_text(encoding='utf-8-sig').splitlines():
    p = line.split('\t')
    if len(p) >= 2 and han(p[0]) and valid(p[1]):
        five[p[0]].add(p[1])
hk = {k:v for k,v in json.loads(hk_file.read_text(encoding='utf-8-sig')).items() if han(k)}
base = {}
for line in (root / 'essay.txt').read_text(encoding='utf-8-sig').splitlines():
    p = line.split()
    if len(p) == 2 and han(p[0]) and p[1].isdigit():
        base[p[0]] = int(p[1])
ht, bt = sum(hk.values()), sum(base.values())


def score(c):
    return 0.75*hk.get(c,0)/ht + 0.25*base.get(c,0)/bt


def common(c):
    return hk.get(c,0) >= 5 or base.get(c,0) >= 1000


exact = defaultdict(set)
prefixes = defaultdict(dict)
for line in third.read_text(encoding='utf-8-sig').splitlines():
    p = line.split('\t')
    if len(p) < 2:
        continue
    code, char = p[:2]
    if not (valid(code) and han(char) and char in five) or code in five[char]:
        continue
    exact[code].add(char)
    # A two-key completion is an actual CJ3 prefix, never an inferred typo.
    if len(code) > 2 and common(char) and not any(f.startswith(code[:2]) for f in five[char]):
        earlier = prefixes[code[:2]].get(char)
        if earlier is None or (len(code),code) < (len(earlier),earlier):
            prefixes[code[:2]][char] = code

assert '應' in exact['igp'] and 'iogp' in five['應']
assert not any(common(c) for c in exact.get('hiw', ()))

with output.open('w', encoding='utf-8', newline='\n') as f:
    f.write('-- Generated from public Cangjie 3/5 code tables; see third-party notices.\nreturn {\n  exact = {\n')
    for code, chars in sorted(exact.items()):
        entries = ', '.join('{' + lua(c) + ', ' + str(common(c)).lower() + '}' for c in sorted(chars, key=lambda c:(-score(c),c)))
        f.write(f'    [{lua(code)}] = {{{entries}}},\n')
    f.write('  },\n  prefixes = {\n')
    for p, choices in sorted(prefixes.items()):
        entries = ', '.join('{' + lua(c) + ', ' + lua(code[2:]) + '}' for c, code in sorted(choices.items(), key=lambda e:(-score(e[0]),e[0]))[:12])
        f.write(f'    [{lua(p)}] = {{{entries}}},\n')
    f.write('  },\n}\n')

print(f'CJ3 alternate pairs: {sum(map(len,exact.values()))}; common: {sum(common(c) for cs in exact.values() for c in cs)}; two-key prefixes: {len(prefixes)}')
for code in ('igp','hiw','ql','lv','ir'):
    print(code, 'exact alternate:', ', '.join(sorted(exact.get(code, ()))), 'prefix:', ', '.join(sorted(prefixes.get(code, {}))))
