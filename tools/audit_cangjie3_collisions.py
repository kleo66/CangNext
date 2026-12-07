"""Read-only audit: identify CJ3 aliases that share an exact CJ5 code."""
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


root, third, hk_file = map(Path, sys.argv[1:])
five_by_char = defaultdict(set)
five_by_code = defaultdict(list)
for line in (root / 'cangjie5.dict.yaml').read_text(encoding='utf-8-sig').splitlines():
    p = line.split('\t')
    if len(p) >= 2 and han(p[0]) and valid(p[1]):
        five_by_char[p[0]].add(p[1])
        if p[0] not in five_by_code[p[1]]:
            five_by_code[p[1]].append(p[0])
hk = {c:v for c,v in json.loads(hk_file.read_text(encoding='utf-8-sig')).items() if han(c)}
base = {}
for line in (root / 'essay.txt').read_text(encoding='utf-8-sig').splitlines():
    p = line.split()
    if len(p) == 2 and han(p[0]) and p[1].isdigit():
        base[p[0]] = int(p[1])
ht,bt = sum(hk.values()),sum(base.values())


def common(c):
    return hk.get(c,0) >= 5 or base.get(c,0) >= 1000


def score(c):
    return 0.75*hk.get(c,0)/ht + 0.25*base.get(c,0)/bt


aliases = defaultdict(set)
for line in third.read_text(encoding='utf-8-sig').splitlines():
    p = line.split('\t')
    if len(p) >= 2:
        k,c = p[:2]
        if valid(k) and c in five_by_char and common(c) and k not in five_by_char[c]:
            aliases[k].add(c)

collisions = {k:cs for k,cs in aliases.items() if five_by_code.get(k)}
common_collisions = {k:cs for k,cs in collisions.items() if any(common(c) for c in five_by_code[k])}
risk = []
for k,cs in collisions.items():
    orig = sorted(five_by_code[k],key=lambda c:-base.get(c,0))[0]
    top = sorted(set(five_by_code[k]) | cs,key=lambda c:(-score(c),c))[0]
    if top != orig:
        risk.append((k,orig,top,sorted(cs),five_by_code[k],hk.get(orig,0),hk.get(top,0)))
risk.sort(key=lambda r:-(r[5]+r[6]))
print(json.dumps({'common_pairs':sum(map(len,aliases.values())), 'distinct_codes':len(aliases),
                  'no_native_exact_code':len(aliases)-len(collisions), 'native_exact_collision_codes':len(collisions),
                  'native_exact_collision_pairs':sum(map(len,collisions.values())),
                  'common_native_collision_codes':len(common_collisions),
                  'predicted_first_candidate_change_codes':len(risk),
                  'predicted_changed_common_native_codes':sum(common(r[1]) for r in risk),
                  'changed_common_native_examples':[r for r in risk if common(r[1])],
                  'jumbled_candidates_for_single_char_codes':{k:sorted(aliases[k]) for k in aliases if len(k)==1},
                  'first_candidate_change_examples':risk[:30]},ensure_ascii=False,indent=2))
