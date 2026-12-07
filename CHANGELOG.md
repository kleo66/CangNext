# Changelog

## 0.7.0 — public beta (2026-12-07)

- Added strict valid-code prefix checking for CJ3/CJ5 and symbol codes (94,897 prefixes).
- Reject impossible keystrokes without adding them to composition; play a native Windows alert sound on x64.
- Space clears a candidate-less composition instead of committing its raw code; Enter retains raw-code commit.
- Retains the Cantonese frequency overlay, true two-key completions, common CJ3 aliases, prediction ordering and direct punctuation.
- Independent Rime schema ID `cangnext`; does not overwrite the standard Cangjie schema.
- Verified all 466 common CJ3 alias pairs within the first nine candidates in the isolated test harness.

This is the first intended public beta. Versions 0.1–0.6.2 were personal development iterations.
