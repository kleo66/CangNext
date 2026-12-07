# Third-party notices / 第三方授權及鳴謝

CangNext's original work is copyright (c) 2026 Kenny Leong and licensed under GPL-3.0. The following upstream components retain their respective licenses. CangNext is not affiliated with or endorsed by the projects below.

| Source | Usage | Upstream license |
| --- | --- | --- |
| [Rime Cangjie](https://github.com/rime/rime-cangjie) | Derived schema; bundled CJ5 code table used in generated alias/prefix/ranking data | Repository LGPL-3.0; installed legacy `cangjie5.dict.yaml` explicitly says GPL |
| [Rime Cangjie Integrated](https://github.com/cangjie-system/rime-cangjie-integrated) | Public CJ3 base table and generated alternate codes | MIT; see [full notice](licenses/MIT-CANGJIE-INTEGRATED.txt) |
| [粵典 words.hk](https://words.hk/faiman/analysis/) | Public-domain character and word frequency data, used for Cantonese ranking and predictions | Public domain; credit appreciated |
| [Rime Essay](https://github.com/rime/rime-essay) | General character frequency baseline | LGPL-3.0 |
| [Rime Weasel](https://github.com/rime/weasel) | Required Windows input method host, installed separately | GPL-3.0 |
| [librime](https://github.com/rime/librime) | Rime engine, installed separately | BSD-3-Clause |
| [librime-lua](https://github.com/hchunhui/librime-lua) | Rime Lua extension, installed separately | See upstream license |
| [librime-predict](https://github.com/rime/librime-predict) | Prediction plug-in and official separately downloaded data asset | Plugin BSD-3-Clause; upstream data asset remains subject to upstream notices |

Thanks to 朱邦復先生 for the Cangjie input method, Rime contributors for the engine and schemas, the Cangjie Integrated maintainers for code-table curation, and the words.hk team for making Cantonese frequency data publicly available.

The downloaded prediction DB is the unmodified upstream asset at [data-1.0/predict.db](https://github.com/rime/librime-predict/releases/download/data-1.0/predict.db); it is not bundled in this repository. Its SHA-256 is pinned in the installer and test harness. No personal prediction database or private user dictionary is distributed.

The Windows x64 sound adapter is original CangNext code and calls the Windows `MessageBeep` API only. Corresponding C source and build instructions are included.

License and attribution copies for the Rime source data: [LGPL-3.0](licenses/LGPL-3.0.txt), [Cangjie authors](licenses/RIME-CANGJIE-AUTHORS.txt), [Essay authors](licenses/RIME-ESSAY-AUTHORS.txt), and the root [GPL-3.0 license](LICENSE).
