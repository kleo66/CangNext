"""Create a prefix index for genuine single-character CJ5/CJ3 codes."""
from collections import defaultdict
from pathlib import Path
import re
import sys
import unicodedata


def han(c):
    return len(c) == 1 and unicodedata.name(c, '').startswith(('CJK UNIFIED IDEOGRAPH', 'CJK COMPATIBILITY IDEOGRAPH'))


def code_ok(value):
    return re.fullmatch(r'[a-y]{1,5}',value) is not None and not value.startswith('yyy')


base, third, output = map(Path,sys.argv[1:])
five = defaultdict(set)
symbols = set()
for line in (base/'cangjie5.dict.yaml').read_text(encoding='utf-8-sig').splitlines():
    parts=line.split('\t')
    if len(parts)>=2 and han(parts[0]) and code_ok(parts[1]):
        five[parts[0]].add(parts[1])
    if len(parts)>=2 and re.fullmatch(r'(?:z[a-z]{0,4}|yyy[a-z]{0,2})',parts[1]):
        symbols.add(parts[1])
codes={code for values in five.values() for code in values} | symbols
for line in third.read_text(encoding='utf-8-sig').splitlines():
    parts=line.split('\t')
    if len(parts)>=2 and code_ok(parts[0]) and parts[1] in five:
        codes.add(parts[0])
prefixes={code[:n] for code in codes for n in range(1,len(code)+1)}
assert 'hoami' in codes and 'hoah' in prefixes and 'hoahi' not in prefixes
assert 'aw' in prefixes and 'awe' not in prefixes
assert 'igp' in codes and 'hiw' in prefixes
with output.open('w',encoding='utf-8',newline='\n') as stream:
    stream.write('-- Valid Cangjie single-character code prefixes (CJ3 + CJ5).\nreturn {\n')
    for code in sorted(prefixes):
        stream.write(f'  ["{code}"] = true,\n')
    stream.write('}\n')
print(f'{len(codes)} genuine codes; {len(prefixes)} valid prefixes')
