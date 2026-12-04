# StackedByBayo

The site serves static HTML. The checked-in HTML is ready for static hosting. The Python build updates those pages from templates and Markdown.

## Publish from the Git archive

For new editorial work, use [StackedByBayo Studio](#stackedbybayo-studio-and-reader-accounts). To maintain a Git-managed article:

1. Create a Markdown file in `content/blog/`, `content/academy/`, or `content/reviews/`. Its lowercase, hyphen-separated filename becomes the URL slug.
2. Add a JSON front matter block between two lines containing `---`. Copy an existing file for the format. Required fields are `title`, `category`, and `excerpt`. Include `dateTime` (YYYY-MM-DD) for dated articles. Optional fields include `introduction`, `categories` (related-reading tags), `image` (absolute URL), `imageAlt`, `readTime`, and `draft` (boolean).
3. Write the body in Markdown. Use level-two headings for main sections since the template supplies the page heading. Fenced code blocks and tables are supported. Only use trusted content in this Git repository.
4. Run the build, review the generated pages and sitemap, and commit the Markdown and generated output together. Keep published filenames stable to preserve their URLs.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/build.py
python3 -m http.server 8000
```

Use a virtual environment for the Python dependency if your system requires one. Open the preview at `http://localhost:8000/`. The custom 404 page and any server-side redirects depend on the production host.

## Homepage edition

Edit `content/home-edition.json` to select the lead story, two secondary stories, Editor’s Picks, and featured stories for each editorial collection. Use the existing article paths, including the trailing slash. Latest Stories includes dated published articles. Add matching `homeTopics` to a Markdown article to make it eligible for a themed collection. Set `homeAnalysis` to true for analysis. The date field records publication by StackedByBayo. Use an optional `date` on each source entry to record the source’s publication date.

## Software hub

Edit `content/software-apps.json` to update directory entries. Keep publisher links on official sites and point each `article` field to a published Software article slug. Software articles use the existing `content/blog/` collection and article URLs. Set `softwareFormat` to `news`, `guide`, `comparison`, `overview`, or `hands-on`, and add platform or subject tags to place the article in filters. News can include `softwareEventDate` for the release or announcement date. For reviews, use `softwareReview` with fields such as `platforms`, `license`, `limitations`, `verdict`, and `evaluation`. Reserve the hands-on label for documented testing.

## Cybersecurity desk

New desk articles use `securityDesk` tags for the section’s editorial collections. Use `securityEventDate` for a verified advisory, disclosure or release date, and keep the article's original publication date in `dateTime`. The existing `security` fields and Markdown tables support affected products, mitigations and official references.

`content/security-vulnerabilities.json` is a manually reviewed selection. Record the actual review date in `checked`. Attribute any numeric `cvss` score with its version and source, and use `kev_added` only when an authoritative source confirms both exploitation and the catalogue date. Advisory dates refer to the cited advisory. Remove obsolete `alert` labels during editorial review. The table and filters consume local records. A future NVD, KEV or vendor integration can supply the same fields after verification and normalization. The deployed page makes no catalogue API calls.

## Publication information

The About, Contact, Editorial Standards, Corrections, Privacy and Disclosures pages use templates in `templates/`. The shared route labels and verified contact address are in `scripts/build.py`. The legacy `contact.html` URL leads to the email-based Contact page.

For a material factual correction to a Markdown article, add a `corrections` entry with its actual `date` (YYYY-MM-DD) and a factual `note` describing the change. The build displays the dated note and uses the later of the correction or `updatedTime` for article metadata. For database-managed articles, place a dated correction note in the existing article body. The dashboard and data model require no changes.

Before publishing the policy pages, verify the production hosting and analytics settings, provider log retention, email handling and retention, and any advertising, affiliate or sponsorship arrangements that are managed outside this repository. Confirm the public contact mailbox is monitored and approve the editorial commitments.

## Article reading template

The article template adds a table of contents to articles with three or more main sections and to tutorials with headings. Use Markdown headings in order, starting at level two. Keep heading text and any explicitly assigned IDs stable after publishing. Use fenced code blocks, Markdown tables, and `!!! note "Title"` followed by an indented paragraph for callouts. For inline captions, use trusted `figure` and `figcaption` HTML. Give embedded iframes descriptive titles and use native controls with captions or transcripts where applicable.

Optional editorial fields in the JSON front matter:

| Field | Use |
| --- | --- |
| `articleType` | `reporting`, `news-summary`, `commentary`, `security-update`, `review`, or `tutorial`. |
| `updatedTime` | An actual update date in YYYY-MM-DD format, on or after publication. |
| `author`, `authorURL`, `authorBio` | Byline details. The existing publication author is used when the byline is omitted. |
| `imageAlt`, `imageCaption`, `imageCredit`, `imageCreditURL` | Supply descriptive alt text for meaningful cover images and credit information as required by the license. |
| `sources` | A list of objects with `label` and absolute `url` fields. |
| `security` | Optional `severity`, `affectedProducts`, `audience`, `recommendedActions`, and `advisories`. Add an authoritative `severitySource` URL whenever a rating is shown. |
| `review` | Optional `productOverview`, `specifications`, `advantages`, `limitations`, `verdict`, and `testingDisclosure`. State whether you tested the product hands-on or evaluated it through research. |
| `tutorial` | Optional `prerequisites`, `troubleshooting`, and `resources`. Use body headings for the steps. |

`advisories` and `resources` use the same link format as `sources`. Structured detail values accept a string or a list of strings. For `severity`, use the source's stated rating as a string.

### Editorial formats

Use the section sequence below as a Markdown outline. Write specific headings when they help readers scan. Open with a short introduction that explains the story or the task. Define unfamiliar terms on first use and include enough detail for readers who want to go deeper.

| Format | Section order | What to establish |
| --- | --- | --- |
| Technology News | What happened → Important details → Why it matters → What’s next | Attribute confirmed details and distinguish scheduled events from expectations. |
| Cybersecurity | What happened → Who is affected → Technical explanation → Recommended actions → Sources | Name affected versions or audiences when verified. Ground severity and mitigation guidance in official advisories. |
| Gadget Reviews | Overview → Features → Strengths → Limitations → Verdict | Disclose whether the evaluation was hands-on or research-based. Tie conclusions to the evidence and to the people the product suits. |
| Tech Academy | What you’ll learn → Prerequisites → Explanation → Practical examples → Key takeaways | State the starting knowledge, tools and environment. Use fenced code with a language identifier, and explain the result readers should expect. |

Provide the actual author, publication date and supporting links when preparing an article. For an undated evergreen Markdown guide, set `"evergreen": true` and omit `dateTime`. The guide appears in its collection, and dated articles take priority in chronological listings. Add references through the existing `sources` field. Use the existing security advisory and tutorial resource fields where appropriate. Use blockquotes for attributed quotations and Markdown admonitions for tips or cautions.

## Site sources

- `templates/` contains the shared page shell and editable home, project and contact markup.
- `scripts/build.py` sets the navigation, section introductions, and canonical domain.
- `content/` is the publishing source. The original blog JavaScript files are retained as migration references.
- Old entry points such as `blog.html`, `blog_details.html`, `writing/`, `portfolio.html` and `contact.html` remain available. The current contact page uses a mailto form and direct email and social links.

## StackedByBayo Studio and reader accounts

The existing Vercel WSGI function serves Studio at `/admin/`. It combines published
Supabase articles with the Markdown archive through the existing public templates.
When Supabase is unavailable, public pages can fall back to the Markdown archive.
The separate scheduled GitHub workflow refreshes the external headline snapshot every
four hours. It writes `assets/data/tech-news.json` and can invoke the existing optional
Vercel deploy hook. It has no access to article drafts or reader accounts.

### Supabase setup

1. In a staging project first, apply [001_editorial.sql](migrations/001_editorial.sql)
   and then [002_studio_and_accounts.sql](migrations/002_studio_and_accounts.sql) in the SQL
   Editor. If the editorial tables and bucket already exist from 001, apply only 002.
   Record the applied versions. Use the same order on the existing production project
   when approved. Migration 002 adds SEO and placement fields, separates session
   purposes, and creates reader profiles and explicit role assignments.
2. In Authentication, enable the email and password provider and **Confirm email**.
   Leave public signups disabled while setting up Studio. Provision or locate the
   confirmed Studio user in Authentication → Users. Assign the role in the SQL Editor
   with the actual Auth user UUID, then add the same UUID to `EDITORIAL_ADMIN_IDS`:

   ```sql
   insert into public.account_roles (user_id, role)
   values ('REPLACE_WITH_ADMIN_AUTH_USER_UUID', 'administrator')
   on conflict (user_id) do update set role = excluded.role;
   ```

   Apply the same setup to every existing Studio administrator before releasing this
   code. The environment allowlist and database assignment are both checked at sign-in
   and on each private Studio request. To revoke Studio access immediately, remove the
   database assignment, then remove the UUID from the Vercel variable. Registration
   creates no privileged role. Editor and moderator values are reserved for future
   permission policies.
3. In Storage, confirm `editorial-images` is private with a 2,800,000-byte limit and
   `image/webp` as its allowed MIME type. The application decodes JPEG, PNG, or WebP,
   checks size and dimensions, and stores a still WebP. Only the server role can access
   the bucket directly. Public image requests require a published article reference.

### Vercel setup

Use the existing Vercel project, the repository root, and `main` as the production branch.
Keep the routes and build settings in `vercel.json`. Enter keys directly into each
appropriate server-side Vercel environment. Staging should use an isolated Supabase
project and its own canonical HTTPS origin.

| Variable | Value |
| --- | --- |
| `EDITORIAL_ORIGIN` | `https://stackedbybayo.site` in Production. Use the exact staging origin when testing. |
| `SUPABASE_URL` | The HTTPS Supabase project URL |
| `SUPABASE_PUBLISHABLE_KEY` | Supabase publishable key or legacy anon key |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase server secret or legacy service-role JWT. Server-side only. |
| `EDITORIAL_ADMIN_IDS` | Comma-separated confirmed Auth UUIDs provisioned as administrators |
| `PUBLIC_ACCOUNTS_ENABLED` | Keep at `0` until the email, security, and staging checks below pass. Set to `1` to enable the reader pages and navigation. |

### Reader account rollout

1. In Supabase Authentication → URL Configuration, set the Site URL to the exact canonical
   HTTPS origin for that project. The email-code flows use forms on that domain.
   Keep any redirect allowlist restricted to domains you control. Leave Google and
   anonymous sign-in disabled.
2. Under Authentication, configure and test [custom SMTP](https://supabase.com/docs/guides/auth/auth-smtp)
   with the publication’s sender address. Set a minimum password length of at least 12,
   keep secure password change enabled, and retain provider rate limits. Use a six- to
   eight-digit email code with a short expiry, such as 10 minutes. Review the email
   limits for the sender and expected sign-up traffic.
3. In [Supabase Email Templates](https://supabase.com/docs/guides/auth/auth-email-templates),
   update **Confirm signup** and **Reset password** with these respective bodies:

   ```html
   <p>Your StackedByBayo verification code is <strong>{{ .Token }}</strong>.</p>
   <p><a href="{{ .SiteURL }}/account/verify/">Verify your email</a></p>
   ```

   ```html
   <p>Your StackedByBayo password reset code is <strong>{{ .Token }}</strong>.</p>
   <p><a href="{{ .SiteURL }}/account/reset/">Reset your password</a></p>
   ```

   The link opens the form and the reader submits the code with their email. Test
   delivery to an address outside the Supabase organization. Keep codes out of
   URLs and request-body logging.
4. Configure a per-client [Vercel Firewall rate limit](https://vercel.com/docs/vercel-firewall/vercel-waf/rate-limiting)
   for POST requests on `/account/*`, `/admin/login/*`, and the direct `/api/publishing*`
   function path. Start with 10 requests per minute per IP and adjust based on observed
   traffic and shared connections. Keep [Supabase Auth rate limits](https://supabase.com/docs/guides/auth/rate-limits)
   enabled. The function uses the publishable API key for Auth requests so
   Supabase may count requests by the function’s egress IP. Edge limits apply before
   the request reaches the function. Review both sets of limits during staging.
5. With staging configured, enable public signups in staging Supabase and set
   `PUBLIC_ACCOUNTS_ENABLED=1` in the staging environment. Complete the staging
   verification below. When separately approved for production, publish the code with
   the feature flag off first, confirm Studio works, then enable signups in production
   Supabase and activate the Vercel flag. To close registration, turn off Supabase
   signups as well as the website flag. The flag controls the site routes and controls.
6. For Studio, open `/admin/login/`, create and save a disposable draft, preview it,
   submit it for review, then publish from the saved article screen. Unpublish it
   afterward. Assign a featured or Editor’s Picks slot when relevant. An explicit
   Studio placement overrides the default for that slot. When placements tie, the most
   recently first-published article wins. The default homepage edition still comes
   from `content/home-edition.json`.

### Diagnose missing Log in or Sign up controls

- In a signed-out browser, open `https://stackedbybayo.site/account/status/`. The expected result is
  `{"enabled":true,"signedIn":false}`. A response of `{"enabled":false}` means the active deployment
  lacks `PUBLIC_ACCOUNTS_ENABLED=1` or a required Supabase setting. In Vercel, check the **Production**
  scope for `PUBLIC_ACCOUNTS_ENABLED`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` and
  `SUPABASE_SERVICE_ROLE_KEY`. Set the flag to `1` after completing the rollout checks above.
  Deploy or redeploy from `main` after editing the settings. An HTTP 404 on the status endpoint points
  to a deployment or route mismatch, so verify the production deployment includes the account routes in
  `vercel.json`.
- If the status is enabled but verification, login or profile saving fails, check Supabase Auth and API
  logs for the request. Make sure Email signups and email confirmations are enabled, confirm the
  existing Resend SMTP settings, and check that both email templates render `{{ .Token }}`.
- Use read-only SQL in Supabase to check for the schema from `migrations/002_studio_and_accounts.sql`.

  ```sql
  select to_regclass('public.reader_profiles') as reader_profiles,
         to_regclass('public.account_roles') as account_roles,
         exists (
           select 1 from information_schema.columns
           where table_schema = 'public' and table_name = 'editorial_sessions' and column_name = 'purpose'
         ) as has_session_purpose;
  ```

  Both table names should be present and `has_session_purpose` should be true. If migration 002 was
  never applied, apply the existing migration once after confirming migration 001 is present. If only
  some objects are present, review the schema before applying anything. This release adds no migration.

### Verification

```sh
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 scripts/build.py
python3 scripts/package_site.py
```

The automated HTTP workflow tests use an isolated provider fixture. On staging, verify
the following against the actual services before enabling production accounts:

- Sign in as the confirmed administrator. Revoke and restore the staging role, checking
  that a previously issued Studio cookie loses access immediately. Check that a
  confirmed reader and an anonymous visitor cannot enter Studio or download draft media.
- Save a disposable article with a JPEG, PNG or WebP cover. Check that the article
  and cover are private before publication, public after publication, and private
  again after unpublishing. Confirm that existing Markdown article URLs still resolve.
- From a non-team test address, register, verify by email, sign in and sign out,
  reset the password, and confirm the previous application session stops working.
  Attempt to sign in before verification and with an invalid or replayed code.
- Create two staging members. With their own Supabase user tokens and the publishable
  key, confirm they can edit their own profiles only. Attempt to change another user’s
  profile, supply a different `user_id` or `created_at`, write `account_roles`, and
  access `editorial_articles`, `editorial_sessions`, or the private bucket directly.
  Expect denied or zero affected rows as appropriate. An anonymous profile read should
  return public fields only. Check that account deletion requires the current password
  and removes the test profile.
- Check disabled and enabled navigation on desktop and mobile, with and without a
  reader session. Exercise the edge rate limit using disposable staging requests.

### Archived member publishing rollout

The publication's current strategy pauses public member publishing. Keep
`MEMBER_PUBLISHING_ENABLED=0` for production. Accounts and public profiles are
independent of that flag. The existing member publishing code, migration and
moderation procedures below are retained for reference if a selected-contributor
program is approved. Do not enable the flag for public registration.

1. Register from a fresh email address, receive the Resend-backed code, and save a public
   profile. Verify the profile from a signed-out browser. Confirm this account cannot enter Studio.
2. In the existing Supabase project, confirm migration 002 is applied. Review and execute
   the exact SQL in [`migrations/003_member_publishing.sql`](migrations/003_member_publishing.sql)
   once. It creates the community article table, ownership policies, and approval trigger.
   It reuses the private editorial image bucket with a separate member-owned object prefix.
3. Confirm migration 003 succeeded before deploying dependent code. In Vercel Production,
   set `MEMBER_PUBLISHING_ENABLED=1` for the deployment from `main`. A signed-out request
   to `/account/status/` should report `enabled: true` and `memberPublishing: true`.
4. Sign in as the test member, create a draft, upload a cover, save, preview and submit.
   Check the private article and image with a second member and a signed-out browser.
   Approve the submission with a different administrator under Studio → Community moderation.
   Verify the article and its image on the homepage, chosen category, search and profile.
   Edit the draft again and confirm the approved version remains live until the new revision
   is approved. Unpublish and confirm the article and image immediately return HTTP 404.

Member cover uploads accept JPEG, PNG and WebP and are normalized server-side. Inline
images use Markdown with an image URL. Public pages read only the approved snapshot,
and author identity comes from the member’s public profile.

### Archive ownership and community design

Markdown remains the source of truth for existing articles. Studio reserves Markdown
slugs, including checked-in drafts. A future opt-in import should retain each
`collection/slug`, publication date, images, and editorial metadata. Test a dry run with
source checksums and exact URL comparisons. Store an explicit route ownership mapping
before handing a route to the CMS. It must distinguish a migrated article that has been
unpublished from a backend outage, so unpublishing cannot revive a checked-in copy.
Validate legacy-only formatting against hardened rendering before enabling each handoff.

For community features, use verified Auth IDs as owners. Use a stable editorial
reference for comments and bookmarks across both Markdown and Studio articles.
Keep official articles and homepage placement server-only. Add features in this order:

1. **Bookmarks** with an owner and editorial reference unique together. Apply owner-only
   select, insert and delete policies. Keep all bookmark data off public profiles.
2. **Comments and reports** with article and author IDs, timestamps and moderated
   visibility. Scope reply parents to the same article with a composite foreign key
   and cap nesting. Keep submitted reports visible to authorized staff and the reporter.
3. **Moderation and reactions** with role checks in RLS and server entry points.
   Write moderation actions to an append-only audit table with actor, target, reason
   and timestamp. Use separate reaction tables with typed foreign keys and uniqueness
   per actor, target and reaction type.
4. **Community posts and editorial submissions** in separate tables, with their own
   visibility and moderation states. Only an authorized editorial action can convert
   an accepted submission into a Studio draft. Define retention and author anonymization
   before connecting these tables to account deletion.

## External technology headlines

The Tech News page reads a same-origin JSON snapshot at `/assets/data/tech-news.json`. It makes one request for that file and never requests publisher feeds from visitors’ browsers. The collector stores headlines, publisher attribution, direct HTTPS links, source dates when valid, topics and first-fetch timestamps. The current sources supply no descriptions or images to the snapshot.

- [Electronic Frontier Foundation RSS](https://www.eff.org/rss/updates.xml) and [copyright policy](https://www.eff.org/copyright). EFF licenses its original material under CC BY 4.0 unless otherwise noted. The feed shows the publisher and links to the original headline.
- [NASA Technology RSS](https://www.nasa.gov/technology/feed/) and [media usage guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/). The feed shows NASA headlines and direct links. Third-party imagery, logos and article text are excluded.

`Refresh Tech News` is scheduled at minute 23 every four hours UTC on GitHub Actions. Repository users with the required GitHub permissions can also run it manually on `main`. The workflow serializes runs and commits only snapshot changes using GitHub’s repository-scoped token. It needs GitHub Actions enabled and permission to push the snapshot to `main` under the existing branch rules. GitHub may delay scheduled jobs and can disable them after 60 days of inactivity in a public repository. See the [GitHub schedule documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

Vercel serves the snapshot from the existing production deployment. If the connected Vercel project does not automatically deploy bot-authored commits, an administrator can test a [Vercel deploy hook](https://vercel.com/docs/deploy-hooks) for the existing project and `main` branch. Save its URL only as the GitHub Actions secret `VERCEL_NEWS_DEPLOY_HOOK` if that route is supported by the project’s plan and collaboration settings. A hook does not replace project authorization. See the [Vercel collaboration requirements](https://vercel.com/docs/deployments/troubleshoot-project-collaboration).

The page initially shows eight headlines and can load up to 48 from the snapshot, with at most 24 per source. Recent cached items survive an upstream outage and expire after 14 days, using the publication timestamp where available. Duplicate links use a stable hash with common tracking parameters, fragment, query order, the `www` prefix and trailing slash ignored. Unrecognised or conflicting topic labels fall back to the publisher’s broad subject area.

For a manual check without updating the repository snapshot, run `python3 scripts/collect_news.py --output /tmp/stackedbybayo-news.json`. Run the production packaging command with `python3 scripts/package_site.py`.
