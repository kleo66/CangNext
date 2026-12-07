"""Build the KL frequency overlay from public words.hk and bundled Rime data.

Public domain data: https://words.hk/faiman/analysis/
The word counts are dictionary-term occurrences, not segmented chat messages.
"""
from pathlib import Path
from collections import defaultdict
import json
import sys
import unicodedata


def han(c):
    return unicodedata.name(c, '').startswith(('CJK UNIFIED IDEOGRAPH', 'CJK COMPATIBILITY IDEOGRAPH'))


def lua(text):
    return '"' + ''.join(f'\\{byte:03}' for byte in text.encode('utf-8')) + '"'


root, char_file, word_file, output = map(Path, sys.argv[1:])
hk_raw = json.loads(char_file.read_text(encoding='utf-8-sig'))
hk = {c: n for c, n in hk_raw.items() if len(c) == 1 and han(c) and isinstance(n, int) and n > 0}
word_counts = json.loads(word_file.read_text(encoding='utf-8-sig'))
base = {}
for line in (root/'essay.txt').read_text(encoding='utf-8-sig').splitlines():
    parts = line.split()
    if len(parts) == 2 and len(parts[0]) == 1 and han(parts[0]) and parts[1].isdigit():
        base[parts[0]] = int(parts[1])
chars = set()
for line in (root/'cangjie5.dict.yaml').read_text(encoding='utf-8-sig').splitlines():
    parts = line.split('\t')
    if len(parts) >= 2 and len(parts[0]) == 1 and han(parts[0]) and parts[1].isascii() and parts[1].isalpha():
        chars.add(parts[0])

# 75% HK usage, 25% general baseline, each normalized independently.
hk_total = sum(hk.values())
base_total = sum(base.values())
combined = {c: round(1e9*(0.75*hk.get(c,0)/hk_total+0.25*base.get(c,0)/base_total))
            for c in chars if c in hk or c in base}
assert combined['排'] > combined['抽']

# Words.hk counts substrings, so use the maximum count of a matching dictionary
# word instead of summing overlapping counts (which would double-count text).
links = defaultdict(dict)
valid_words = 0
for word, count in word_counts.items():
    if not isinstance(count, int) or count < 5 or not 2 <= len(word) <= 12 or not all(han(c) for c in word):
        continue
    valid_words += 1
    for n in range(1, min(4,len(word))):
        head, nxt = word[:n], word[n]
        if nxt in chars:
            links[head][nxt] = max(count, links[head].get(nxt, 0))

predictions = {head: [c for c, _ in sorted(options.items(), key=lambda e:(-e[1],e[0]))[:6]]
               for head, options in links.items()}
assert predictions['數'][0] == '字'
assert predictions['台'][0] == '灣'
assert predictions['點'][0] == '解'

with output.open('w',encoding='utf-8',newline='\n') as stream:
    stream.write('-- Public-domain Words.hk corpus frequency overlay, combined with public Rime baseline.\nreturn {\n  weights = {\n')
    for c,w in sorted(combined.items()):
        stream.write(f'    [{lua(c)}] = {w},\n')
    stream.write('  },\n  common = {\n')
    # Longer incomplete codes only suggest common real characters by default.
    for c in sorted(chars):
        if hk.get(c,0) >= 5 or base.get(c,0) >= 1000:
            stream.write(f'    [{lua(c)}] = true,\n')
    stream.write('  },\n  predictions = {\n')
    for head, tail in sorted(predictions.items()):
        stream.write(f'    [{lua(head)}] = {{{", ".join(lua(c) for c in tail)}}},\n')
    stream.write('  },\n}\n')

print(f'HK characters: {len(hk)}; combined character weights: {len(combined)}; eligible words: {valid_words}; association heads: {len(predictions)}')
for h in ('數','台','點','唔','我','佢'):
    print(h, '->', ' '.join(predictions.get(h, [])))
