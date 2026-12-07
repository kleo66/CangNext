# Test report · v0.7.0

The regression harness runs the installed Weasel Rime DLL against a **disposable profile**, copying only the public CangNext release files and pinned official prediction database. It does not read personal Rime dictionaries.

Validated on Windows x64, Weasel 0.17.4 / librime 1.13.1:

| Test | Result |
| --- | --- |
| `igp`, `iogp` → 應 | PASS |
| `hi`, `ql`, `lv`, `ir` → 鬼、排、數、台 | PASS |
| `hiw`: no unwanted suggestions; Backspace recovers `hi` | PASS |
| `hoami` → 得; `hoahi`: reject final `i` | PASS |
| `awe`: reject final `e` | PASS |
| Space with no candidate: clear, no English commit | PASS |
| Enter with no candidate: commit current raw code | PASS |
| x64 native sound adapter loads | PASS (audible output depends on OS sound settings) |
| 點→解, 台→灣, 數→字, 應→該 | PASS |
| Chinese period, `@`, English-mode prediction guard | PASS |
| Common CJ3 aliases in first 9 candidates | **466/466** |

Single machine median processing plus first-page candidates: `n` 2.82 ms, `q` 2.92 ms, `h` 2.93 ms, `m` 2.89 ms. These are local harness measurements, not universal end-to-end latency guarantees.

## Reproduce

Install Python 3 and Weasel 0.17.4 and download the official prediction DB specified in [INSTALL.md](INSTALL.md). Run from repository root:

```powershell
python tools/test_rime.py --weasel-dir 'C:\Program Files\Rime\weasel-0.17.4' --public-db 'path\to\predict.db'
```

Generated tables can also be rebuilt using the bundled upstream snapshots and the standard Rime `data` folder; see [DATA.md](DATA.md).
