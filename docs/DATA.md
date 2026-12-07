# Data and reproducibility

Raw inputs are public upstream data, not exported from a user profile. The two Words.hk JSON files contain corpus frequencies (not private conversations). `data/upstream/cangjie3-base.dict.yaml` is the MIT upstream CJ3 base table. Standard Rime inputs are taken from Weasel 0.17.4's shared `data/` directory, not `%APPDATA%`.

| Input | SHA-256 |
| --- | --- |
| `cangjie5.dict.yaml` | `db55d7bd597d1c82d9a8c4b42beda2d8e40567dbba94a5429917816f43e88460` |
| `essay.txt` | `ae37983a4216145a6854375f21016358470c5dcf5ae9f6a54c29801e70b4d824` |
| `cangjie3-base.dict.yaml` | `365603b504506dbbdca885783fd2623d727affb56e1a3f183b7f7de61ac62744` |
| `words-hk-charcount.json` | `459c208b274ef500065eb779556fdceba5bf0da655e0106a39ddcc4d7e70818c` |
| `words-hk-wordcount.json` | `5bf6e8375521731b3de3a0232288fc591acaac88ef119d7e9780595393669e1d` |

The first two files are distributed in the official [Weasel 0.17.4 release](https://github.com/rime/weasel/releases/tag/0.17.4), and their upstream source repositories are [Rime Cangjie](https://github.com/rime/rime-cangjie) and [Rime Essay](https://github.com/rime/rime-essay). The snapshots here retain the original file content and upstream licensing; see [third-party notices](../THIRD_PARTY_NOTICES.md).

From the repository root, regenerate the three Lua tables with Python 3:

```powershell
python tools/build_hk_frequency.py data/upstream data/upstream/words-hk-charcount.json data/upstream/words-hk-wordcount.json rime/lua/cangnext_hk_frequency.lua
python tools/build_cangjie3_aliases.py data/upstream data/upstream/cangjie3-base.dict.yaml data/upstream/words-hk-charcount.json rime/lua/cangnext_cangjie3_aliases.lua
python tools/build_valid_prefixes.py data/upstream data/upstream/cangjie3-base.dict.yaml rime/lua/cangnext_valid_prefixes.lua
```

The frequency overlay combines normalized HK character frequency (75%) and Rime Essay (25%) as a heuristic, not a universal ranking guarantee. Words.hk word counts are dictionary-term occurrences, not segmented chat, so overlapping word counts are not added together. The guard recognizes genuine code prefixes, independently of candidate ranking preferences.

## Native system sound

The x64 DLL is built from `native/beep.c`. In a Visual Studio x64 Native Tools prompt:

```bat
cl /nologo /c /O2 /GS- /Zl native\beep.c /Fobeep.obj
link /DLL /NOENTRY /NODEFAULTLIB /MACHINE:X64 /OUT:rime\lua\cangnext-beep-x64.dll beep.obj User32.lib
```

The adapter has no Lua stack access, key hooks or network interface; it calls the Windows `MessageBeep` API and returns.
