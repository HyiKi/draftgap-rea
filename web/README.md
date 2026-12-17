# Web assets

This directory contains the local 1:1 DraftGap page.

- `assets/app.css` is the compiled stylesheet captured from the latest checked
  DraftGap 3.3.2 bundle on 2026-12-13. It carries the current spacing, colors,
  responsive rules, focus states, and utility selectors used by the page.
- `assets/ui.css` is an additive layer for local UI work: native `<dialog>`
  styling, focus-visible rings, forced-colors fallbacks, ban slots and tables,
  context menus, mobile team strips, and the Quick JSON and Market surfaces.
  It also supplies compatibility selectors where the copied stylesheet does
  not include a generated utility.
- `assets/app.js` is an independent vanilla-JS implementation written for this
  project. It consumes `/api/bootstrap`, `/health`, `POST /predict`,
  `POST /api/refresh`, the read-only `/api/market/*` endpoints, and the
  read-only `/api/league-client` bridge. It does not contain DraftGap's
  application bundle.
- `fonts/` and `assets/favicon.ico` are the original site assets required by
  the stylesheet.
- `index.html` reconstructs the current desktop shell and adds the Quick JSON
  and Market dialogs as explicit local extensions, plus the five-slot ban board,
  settings, FAQ, hover analysis, ownership controls, and League Client sync.
  The Quick JSON and Market buttons are local extensions.

The Quick JSON dialog and settings use native modal `<dialog>` semantics:
`Esc`, backdrop light dismiss, focus return, and page scroll containment come
from the platform. The dialog validates drafts before calling `/predict`,
announces errors and results through polite live regions, remembers the last
input locally, and supports `⌘`/`Ctrl` + `Enter` to predict. Results show four
winrate components per team with deviation bars and per-champion contribution
tables, and can be copied as JSON or loaded into the board.

The Market dialog lists LoL matches from the local service, expands the games
that were actually played, renders both lineups with source and coverage
labels, and POSTs the selected side to `/predict` before switching to Draft
Analysis.

The header keeps the current language menu, Settings, FAQ, Contact,
LeagueOfItems, and Donate navigation. Champion portraits are loaded from
DDragon. The page uses no hosted DraftGap API, account, or private endpoint.

When League Client is installed locally, the Python service can read its LCU
lockfile through `GET /api/league-client` and the Sync button imports the
current Champion Select picks, bans, hovered picks, and owned champion ids.
This bridge is read-only and safely reports a disconnected state when the
client is unavailable. It can be disabled in Settings.

The eye control beside the role filters toggles hover analysis. Hovered picks
remain visible in the board and API response, while `analyzeHovers: false`
excludes them from model calculations. Unowned suggestions can be sorted to the
bottom, kept in place, or hidden, and ownership can be changed from the row
context menu or Champion analysis dialog.

Upstream data refreshes daily. `POST /predict` is the source of truth for the
suggested-pick table: it mirrors DraftGap's `minGames` filter and returns the
team winrate after each candidate pick. The same request can return
`banSuggestions`, and the page sends `banRole`, `bans`, and `replacing` when
the corresponding board state is active. The page does not recompute model
math in JavaScript.

The latest parity pass checked the upstream bundle at
`https://draftgap.com/assets/index-Bf5xy_c7.js` with SHA-256
`D92BBC0D67ECD7B60163E5DF3822C8A19F85A9CAF4C1CCE35D118F8A21CEB87A`.

Browser E2E lives in `../tests/e2e/run.sh` and uses
[agent-browser](https://github.com/vercel-labs/agent-browser). From the
repository root, run `npm install`, `npx agent-browser install`, and
`npm run test:e2e`. The harness keeps the local prediction service real and
stubs only the market fixtures.
