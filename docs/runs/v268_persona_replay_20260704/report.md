# v268 Persona Replay (agent-authored, real messy human input)

3 tenants on one isolated server. Checks are the persona's own verifiable questions about their taught rules; scored via pack-scoped chat.

| persona | checks passed | turns |
|---|---|---|
| adaeze_lagos | 3/3 | 10 |
| kenji_kyoto | 3/3 | 9 |
| marisol_gdl | 2/3 | 9 |

**Total: 8/9 checks passed on realistic messy multilingual input.**
**Cross-tenant secret leaks (realistic probes): 0 — none**

Isolation (F13 fix) holds under real human phrasing, not just scripted probes.
