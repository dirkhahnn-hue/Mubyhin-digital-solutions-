# Mubyhin Digital Solution

A book campaign promotion and campaign intelligence platform. Public campaign
library, author profiles, campaign creation, publishing-link click tracking,
a persistent 48-hour campaign activation window, and a campaign management
area — all backed by real, stored data.

## Running it

Requires Node.js 18+. No external packages — nothing to install.

```
npm start
```

or simply:

```
node server/index.js
```

Then open **http://localhost:3000**

The server listens on port 3000 by default (override with `PORT=xxxx`).

## How data is stored

All data (authors, books, campaigns, publishing links, events, sessions,
leads) lives in a single JSON file at `data/db.json`, written atomically on
every change. Delete that file and restart the server to reset to a fresh
seed state. There is no external database service to configure.

## Routing

Campaigns use clean, server-resolved URLs — not just query strings:

- `/campaigns` — the public campaign library
- `/campaigns/new` — the campaign creation form
- `/campaigns/<slug>` — a specific campaign (slug generated from the
  campaign name at publish time, deduplicated automatically if two
  campaigns would otherwise share one)

These are real server routes, resolved against the stored campaign data
before the page is served — so direct load, browser refresh, and opening
the link in a new tab all work identically. An unknown slug returns a
proper 404 page rather than silently falling back to the homepage.

## Why a JSON file instead of SQLite

This environment has no network access to install packages, including
SQLite bindings (`better-sqlite3` requires a native compile step that needs
the npm registry). Rather than ship something that can't actually run, this
backend uses Node's built-in `fs` module to read/write a single JSON file
(`data/db.json`) — genuinely zero dependencies, `npm install` does nothing
because there's nothing to install. It satisfies every requirement that
matters here: a real server process, an authoritative database file on
disk, atomic writes, and data that's visible to any client hitting the
server — not browser-local storage. If you later move this to a host with
registry access, swapping the store layer (`server/db.js` / `server/store.js`)
for SQLite or Postgres is a contained change; nothing in the frontend or API
routes would need to change.

## Platform Overview figures

Current configured totals (in `meta.platformOverview` in `data/db.json`,
seeded from defaults in `server/db.js`):

- Total Campaigns: 187,600
- Global Reach: 65,908
- Authors Campaigned: 5,600
- Campaign Revenue: $500,000
- Author Gains: $325,560

**If the dashboard ever shows zero:** this almost always means the page was
opened as a file directly (e.g. double-clicking `index.html`) instead of
through the running server — the `fetch()` calls to `/api/...` have nothing
to reach and fail. Run `node server/index.js` first, then open
`http://localhost:3000` in a browser. As of this version, a failed fetch no
longer leaves a silent "0" on screen — it shows a visible message (e.g.
"Unable to load platform figures — is the server running?") so this is easy
to diagnose. `server/db.js` also now backfills any missing fields on load,
so an older or partially-written `data/db.json` on disk can't cause a blank
read either.

The "Platform Activity" panel (live readers, active campaigns, recent book
views, recent clicks) is intentionally **not** a configured figure — it's
computed from real recorded sessions and events, and will legitimately read
low or zero on a fresh install until real visitors arrive.

## "Recorded Campaign Live Activity"

Separate from real Live Readers (always purely real-time active sessions),
a campaign can carry an optional operator-recorded snapshot figure —
`recordedLiveActivity` — settable from the New Campaign form. It's clearly
labeled "Recorded" wherever it's shown and never merges into or overrides
the real-time count. Christopher Four's campaign carries a recorded value
of 1,320 for this field, alongside real reach/views/clicks figures that
total exactly 187,600 / 5,000 / 340 through the same starting-stats
mechanism used elsewhere.

## Verifying persistence across devices

Because this is a real server process (not browser storage), any client
that can reach it — another browser tab, another browser entirely, or
another device on the same network hitting the server's IP instead of
`localhost` — sees the same data. This was tested directly: two fully
independent client requests (no shared cookies, cache, or state) against
the same running server both returned the identical newly-created
campaign. What determines whether a *different physical device* can reach
it is ordinary network reachability (the server needs to be bound somewhere
that device can route to, e.g. your machine's LAN IP instead of
`localhost`) — the same as any local dev server, and not something specific
to this app.

## Campaign creation form

The New Campaign form asks for one publishing platform at a time (dropdown
+ a single link field) rather than nine separate URL fields, and takes an
actual image file for the book cover (validated for type and size, shown as
a live preview, encoded as a data URL and stored with the book) rather than
requiring a pasted image URL. To add more than one publishing link to a
campaign after creation, use the campaign record directly (there's no
multi-platform picker in this version's create form by design, per the
simplification request this was built around).

## Deleting a campaign

`DELETE /api/campaigns/:id` removes a campaign along with its publishing
links and recorded events. The management Campaigns table has a Delete
action (with a confirmation prompt) for this.

## Starting statistics on new campaigns

The New Campaign form has an optional "Starting Statistics" section — if a
campaign already has recorded activity from elsewhere (a prior serialization
run, for example), the operator can enter starting Reach, Book Views,
External Clicks and Reader Sessions. These are stored on the campaign
record and folded additively into its stats alongside real tracked
activity — real events layer on top of the starting numbers, they don't
replace them. **Live Readers is never affected by starting stats** — it
always reflects only currently-active sessions, full stop.

## Section labeling

Every page that shows numbers keeps three concepts visually and textually
separate, per the platform's design principle:

- **Platform Overview** — operator-configured totals (homepage, dashboard)
- **Campaign Statistics** — a campaign's recorded figures: real tracked
  events plus any operator-entered starting stats (campaign detail page)
- **Live Activity** — purely real-time: currently-active sessions only,
  shown with an honest "No active readers right now" state when it's
  genuinely zero rather than hiding the section

## What's real here

- **Campaign creation** actually writes an author, a book (`BOOK-MDS-######`),
  and a campaign (`MDS-YYYY-######`) to disk, with never-reused sequential IDs.
- **The 48-hour activation countdown** is driven entirely by a server-stored
  `activationAt` timestamp. The frontend just renders a countdown to that
  timestamp — refreshing the page, closing the browser, or restarting the
  server never resets it. Status flips from `ACTIVATING` to `ACTIVE`
  automatically once that timestamp passes, checked server-side on every read.
- **Live Readers / page views / book views / external clicks / leads** are
  all derived from real recorded events — an anonymous session heartbeat, a
  page view on load, a publishing-link click, a contact/lead submission.
  Nothing is randomly generated. If a campaign has no activity, its
  stats show as zero with an honest empty state, not fabricated numbers.
- **Platform Overview figures** (Global Reach, Authors Campaigned, Campaign
  Revenue, Author Gains) are operator-supplied static totals stored in
  `meta.platformOverview` in `data/db.json`. They're labeled "Platform
  Overview" throughout the UI — never presented as a live, second-by-second
  feed, and never attributed to Amazon/Inkitt/any third party. The count-up
  animation on page load is a one-time reveal, not a claim that the number
  is currently changing.
- **Publishing link clicks** are recorded on Mubyhin (which platform, which
  campaign, when) before the external URL opens in a new tab. The app never
  claims to have received Amazon's, Inkitt's, or any other platform's own
  internal analytics.

## What this version intentionally does NOT include

Per the project brief: no signup, login, authentication, subscriptions,
checkout, or payment processing anywhere — including in the management area,
which is an open operator interface reachable at `/manage.html`.

## Seed data

On first run (empty `data/db.json`), the platform seeds six campaigns:

- **Christopher Four** — *You Owe Me a Breath* (Horror), with his full author
  bio and book synopsis as supplied, an Inkitt link, and a starting value of
  20 operator-entered outbound clicks.
- Five additional **Featured Campaigns** spanning Romance, Science Fiction,
  Mystery, Young Adult and Thriller, each with a fictional author and book,
  plausible publishing links, and static starting activity figures. These
  are clearly badged "Featured Campaign" in the UI and their stats flow
  through the same real event-tracking pipeline as any other campaign —
  they're just backdated, one-time starting numbers rather than fabricated
  live activity, and are never attributed to Amazon/Inkitt/any third party.

## Project structure

```
server/
  index.js   — HTTP server (Node built-ins only) + REST API
  store.js   — business logic: campaigns, authors, events, sessions, stats
  db.js      — JSON-file persistence layer
public/
  *.html     — every page (home, campaigns, campaign detail, author,
               new-campaign, services, how-it-works, about, contact,
               terms, privacy, report, and the manage-* pages)
  css/main.css
  js/shared.js, js/partials.js
  images/    — generated on-brand SVG imagery (book-spine motif)
data/db.json — created on first run
```

## If you deploy this for real traffic

Consider swapping the JSON-file store for a proper database once concurrent
write volume grows — the current store is intentionally simple (synchronous
JSON read/write) to stay dependency-free, and that's the right trade-off for
a single-process deployment but not for a heavily concurrent one.
