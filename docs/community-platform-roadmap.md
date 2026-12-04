# StackedByBayo community platform roadmap

**Archived.** StackedByBayo is an independent technology publication. Social features and public member publishing are paused. Any future contributor program will be limited to selected writers and require editorial approval.

## Phase 1 — Public experience

Keep Vercel, the Python renderer, Supabase, and the existing publishing and account flows. The public catalogue combines committed Markdown and published editorial rows at their established URLs. Build the homepage around curated editorial, a chronological feed, topic navigation, and real external headlines. Share card typography, bylines, and image constraints across the homepage and category pages. Continue using the same article templates and storage endpoints. Introduce community surfaces as their underlying features ship.

Release gate: anonymous and authenticated publishing regression tests, clean static generation and Vercel packaging, responsive light and dark theme checks, and no changes to production data.

## Phase 2 — Member identity and community Studio

- Extend the existing verified reader identity with opt-in public cover images and validated social links. Keep unique usernames and reserve system names. Expose an explicit public field list and derive contribution history from public content. Keep email, Auth metadata, roles and moderation records private.
- Add community articles and immutable revisions alongside the editorial tables. Use a separate, stable community URL namespace. Store a published revision pointer so private draft edits cannot leak or replace an approved revision. Use authenticated ownership checks and RLS on every read and write. Assign moderator privileges through provisioned roles.
- Reuse the Studio’s Markdown pipeline and implement rich-text editing as a structured authoring surface that round-trips supported Markdown, including tables, links, fenced code and images. Validate metadata and uploads on the server. Use a dedicated private media bucket, validate and optimize uploads, and authorize media against the published revision before public delivery.
- Add submission, review, changes requested, approval, withdrawal and removal. Keep editorial approval independent. Give moderators a report queue and append-only action log with reasons. Validate transitions and perform approval plus revision promotion in one transaction. Keep previews session-bound and uncached.
- Introduce community labels and profile article lists only when approved contributions exist. Test anonymous, owner, other member, moderator and administrator access with a staging Supabase project. Apply additive migrations first, then enable feature flags.

## Phase 3 — Interactions, discussions and Stack Points

- Add unique member follows, topic follows, article likes, private bookmarks, and threaded discussions with author-owned edits, report handling and moderation. Enforce uniqueness and prevent self-follows and self-likes at the database boundary. Build Following and Bookmarks from those real records. Expose follower counts and lists according to member visibility settings.
- Define configurable, versioned scoring rules and an append-only server-owned points ledger. Use unique source-event keys and transactional writes so retries cannot award points twice. Support auditable reversals when interactions are removed or found abusive. Restrict scoring functions and ledger access. Keep application roles separate from ranks.
- Seed ranks at 0 Newcomer, 50 Contributor, 150 Explorer, 500 Specialist, 1,500 Expert, 5,000 Innovator and 15,000 Stacked Legend. Derive badges and public reputation from the ledger, subject to privacy settings. Publish leaderboards and contributor panels only when eligible participation exists.
- Validate verified accounts, visibility and article eligibility for interactions. Add per-account and per-client rate limits for posting, reporting and voting. Quarantine suspicious bursts, reciprocal voting rings and throwaway-account activity. Review abuse reversals and retention with moderators before launch.

## Phase 4 — Discovery, ranking and operations

- Serve Latest by publication time with cursor pagination. Build Following from followed members and topics. Rank Trending with configurable, time-decayed eligible engagement and article freshness. Use explicit time windows for Top Today, Top This Week and Top This Month, with deterministic ties.
- Choose Community Spotlight from eligible community articles with the most valid likes in the editorial week. Exclude removed, quarantined and ineligible content. Keep editor-selected features and picks independent. Add Trending Discussions, Popular Topics, Top Contributors and Rising Writers once supporting data is available. Consider For You after documenting ranking inputs and member privacy controls.
- Index published search metadata and feed queries. Start with database aggregates and add cached ranking snapshots as load grows. Invalidate public entries on unpublish and moderation. Track query latency, queue depth, spam and ranking anomalies without logging secrets or private drafts.
- Release with staged migration reviews, cross-role RLS tests, concurrency and duplicate-event tests, XSS and upload tests, moderation drills, deployment smoke tests, and a rollback plan that disables features while preserving stored contributions.
