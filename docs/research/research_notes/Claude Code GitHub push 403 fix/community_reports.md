# Community reports: Claude Code cloud-session GitHub push 403 and "GitHub access" errors

Scope: user reports (GitHub issues on anthropics/claude-code, plus official docs for context) of 403 on `git push` from claude.ai/code cloud sessions, "GitHub access" / repo-attach errors, and what fixed them. Research done 2026-12-01. Source types are marked: [issue-page] = fetched issue page; [search summary only] = WebSearch result text, page not opened; [official docs] = fetched Anthropic docs. "Reporter-confirmed" means the person who filed or commented said the fix worked.

Coverage note: no Reddit, Hacker News, Stack Overflow, Discord or blog reports on this symptom turned up. Searches for Reddit and HN returned only GitHub issues and Anthropic docs. Do not infer that such threads don't exist, only that search did not surface them. The only blog-type results were unrelated (dev.classmethod.jp posts on multi-repo sessions).

## 1. Which exact error strings appear, where, and in which issues?

### Takeaway
The dominant community symptom is "reads work, writes 403". The git client prints `The requested URL returned error: 403` against the local session proxy `http://127.0.0.1:<port>/git/<owner>/<repo>/`, and the GitHub MCP write tools return `403 Resource not accessible by integration`. The user-facing string "Claude doesn't have GitHub access to <owner>/<repo> for your organization" was NOT found verbatim on any page I fetched; closest strings are listed below.

### Cited Findings
- Push error via session proxy: `fatal: unable to access 'http://127.0.0.1:41729/git/<owner>/<repo>/': The requested URL returned error: 403`, with GitHub API writes returning `403 Resource not accessible by integration` while reads return 200 — [#80766, closed dup of #77482, Aug 15 2026](https://github.com/anthropics/claude-code/issues/80766) [issue-page]; also [#80655](https://github.com/anthropics/claude-code/issues/80655), [#77482](https://github.com/anthropics/claude-code/issues/77482), [#80704](https://github.com/anthropics/claude-code/issues/80704) [issue-page]
- Proxy response body: `remote: Permission to <owner>/<repo>.git denied to <owner>.` followed by the same 403 — [#57009 (May 2026)](https://github.com/anthropics/claude-code/issues/57009), [#81282 (Jul 2026)](https://github.com/anthropics/claude-code/issues/81282), [#76547 (Jul 2026)](https://github.com/anthropics/claude-code/issues/76547) [issue-page]
- Variant where git hits github.com directly with no Authorization header on `git-receive-pack`; the REST call to the repo returned `"GitHub access is not enabled for this session. An org admin must connect the Claude GitHub App for this organization."` while `/user` returned 200, and `add_repo(access="push")` returned `MCP error -32003: MCP tool call requires approval` which never completed — [#85478 (Aug 10 2026)](https://github.com/anthropics/claude-code/issues/85478) [issue-page]. This is the nearest verbatim match to the "doesn't have GitHub access ... for your organization" wording.
- Session `list_repos` reports `"can_push": true` for repos where push 403s, so that flag is not a reliable indicator — [#77482 comment of Aug 21](https://github.com/anthropics/claude-code/issues/77482), [#76547](https://github.com/anthropics/claude-code/issues/76547), [#81282](https://github.com/anthropics/claude-code/issues/81282) [issue-page]
- Cowork/desktop-connector variant: title "GitHub access to this repository is not enabled for this session." (Nov 11 2026, open, stale, no fix) — [#109119](https://github.com/anthropics/claude-code/issues/109119) [issue-page]
- App-state variant on the connector settings page: "The Claude GitHub App on [account] isn't connected. Only [account] can connect it. Sign in to GitHub as [account]." even though the app is installed (Nov 10 2026, open) — [#108727](https://github.com/anthropics/claude-code/issues/108727) [issue-page]
- Token-expiry variant (transient): `fatal: could not read Password for 'http://local_proxy@127.0.0.1:41729': terminal prompts disabled` / `MCP server "github" requires re-authorization (token expired)`; resolved by reconnecting, but the 403 persisted — [#80655](https://github.com/anthropics/claude-code/issues/80655) [issue-page]
- Install-completion variant for personal-plan users: after installing the GitHub App, "Complete GitHub connection" lands on "You don't have access to organization settings. Organization settings are available on Claude Team and Enterprise plans."; repo returns 404 afterwards; closed as dup of #18467 — [#78761 (Jul 18 2026)](https://github.com/anthropics/claude-code/issues/78761) [issue-page]
- Cloudflare-like variant: `RPC failed; HTTP 403 curl 22` on `git-receive-pack` with `Server: cloudflare` header; closed dup of #57356 — [#57829 (May 10 2026)](https://github.com/anthropics/claude-code/issues/57829) [issue-page]
- Search surfaced further related titles not opened by me: #11153 "Claude Code cannot push to GitHub - 403 errors", #35612 "Git push failing with HTTP 403 error", #61189 (git push and GitHub MCP refuse changes under .github/workflows), #57356 (proxy rejects pushes to existing main with 403 while new branches succeed), #79393 ("Resource not accessible by integration" 403), #89747 (GitHub connector shows authorized but not installed) — [search summary only: claudeissues.com mirror results](https://claudeissues.com/issue/57009-bug-claude-code-web-session-loses-github-push-access-mid-project)

### Inferences
- "Resource not accessible by integration" is GitHub's standard message for an app/installation token lacking a permission; combined with `Authorized OAuth Apps` showing Claude but `Installed GitHub Apps` empty (reported in #57009, #79050, #80655, #80704, #88333, #82579, #81282), the most common reported state is "OAuth grant exists, App installation does not".

### Gaps
- The exact string "Claude doesn't have GitHub access to <owner>/<repo> for your organization" was not found on any fetched page or in search results; the #85478 quote is the closest. It may be a UI-only string not yet written up in public issues.
- "Repository not found" as a literal error from the attach step: not found. Closest are the 404s (`GET .../branches: 404 Not Found`, `GET /repos/...: 404`) in #80704 and #78761.
- The literal "already attached" string was not found. See section 5 for the closest: `status: already_present` from `add_repo`.

## 2. Which fixes were reporter-confirmed vs only suggested, ranked by independent confirmations?

### Takeaway
Only two fixes have any reporter confirmation, and each rests on a handful of people: (a) pushing with a user-supplied PAT or from a local machine (workaround, not a fix), and (b) installing the Claude GitHub App from github.com/apps/claude and then starting a NEW session (one explicit commenter, not confirmed by the issue's original reporter). Disconnect/reconnect, session restart and OAuth revoke were tried by many and reported as NOT working.

### Cited Findings
Ranked (most to least independently confirmed):

1. Workaround, PAT / local push (confirmed by multiple independent users, works around the problem rather than fixing it)
   - AlteonSolutions: "refreshing and providing a new PAT fixed it, though the cause was unclear" (May 9); vikash-reddy put a PAT in the prompt and pushed to a token-embedded URL (May 9); jfoo1984 same workaround, also found a new session had the problem (May 10) — [#57009](https://github.com/anthropics/claude-code/issues/57009) [issue-page, reporter-confirmed workaround]
   - AfterAtlasJoe pushed manually with a fine-grained PAT scoped to the repo — [#81282 comment Jul 27](https://github.com/anthropics/claude-code/issues/81282) [issue-page, reporter-confirmed workaround]
   - Rinntelligence exported a git bundle and pushed from their own machine with personal credentials; succeeded — [#80655](https://github.com/anthropics/claude-code/issues/80655) [issue-page, reporter-confirmed workaround]
   - #85478 report: workaround was `git bundle` or `git format-patch`, pushed from a local machine — [#85478](https://github.com/anthropics/claude-code/issues/85478) [issue-page]
   - Caveat: a PAT pasted into a prompt lands in the session transcript; scoped fine-grained token and rotation recommended (noted by the issue-page summarizer, not by a reporter).
2. Install the GitHub App, then start a new session (one commenter, steps given, no confirmation from the original reporter)
   - basilevs (Jul 31 2026): (1) check github.com/settings/installations; if Claude appears only under Authorized OAuth Apps and not Installed GitHub Apps, that is the cause; (2) install from github.com/apps/claude and grant the repo (or all repos); (3) start a new session, because credentials are minted when the container starts so an existing session keeps its read-only token — [#57009 comment](https://github.com/anthropics/claude-code/issues/57009) [issue-page; fix described by commenter, no explicit "it worked" statement was reported]
   - The official docs independently say private repos are reachable only where the Claude GitHub App is installed with repo access, and that an org owner may need to approve the install — [web-quickstart](https://code.claude.com/docs/en/web-quickstart.md) [official docs]
   - Suggested only (unconfirmed): Ben-Home proposed checking installations and Contents read/write on the app in #79050 (Jul 19), #80704 (Jul 23) and #85478 (Aug 11) — none of the reporters confirmed — [#79050](https://github.com/anthropics/claude-code/issues/79050), [#80704](https://github.com/anthropics/claude-code/issues/80704), [#85478](https://github.com/anthropics/claude-code/issues/85478) [issue-page, suggested only]
3. Unexplained self-resolution
   - Colt-Action (reporter of #77482) said on Nov 6 2026 it is "more or less solved" and that a new laptop connected without problems; no cause described — [#77482](https://github.com/anthropics/claude-code/issues/77482) [issue-page, reporter-stated, cause unknown]

Tried and reported as NOT working:
- Disconnect and reconnect GitHub in claude.ai settings, several times: #57009, #77482, #82579, #88333, #80655 (no repo picker or install screen appeared on reconnect) [issue-page]
- Closing and reopening the session (new proxy port, 403 persisted): #57009 [issue-page]
- Revoking the OAuth grant and forcing re-auth via `claude.ai/customize/connectors?auth_start=github&auth_start_force=1`: #77482 comment Aug 21 [issue-page]
- Disconnect/reconnect made it worse (read went 200 to 404, clone 403): #80704 [issue-page]
- Fresh session, cloud environment set to "Trusted" network access: #82579 [issue-page]
- Repo delete and recreate under same name left it read-only; reporter hypothesised a stale cached repo ID after recreation (unconfirmed): #76547 [issue-page]
- Fixes not reported by anyone: "Only select repositories" edits, rename/case fixes, and waiting for propagation did not appear as confirmed fixes in any fetched issue. Official docs mention the installation's repository access must include the repo — [web-quickstart](https://code.claude.com/docs/en/web-quickstart.md) [official docs].

Other documented fixes for adjacent symptoms (official docs, not community-confirmed):
- Use `/web-setup` to send the local `gh auth token` so sessions reach any repo that token can access with no GitHub App installation; on Team/Enterprise this requires an Owner to enable Quick setup — [web-quickstart](https://code.claude.com/docs/en/web-quickstart.md), [claude-code-on-the-web](https://code.claude.com/docs/en/claude-code-on-the-web) [official docs]
- If `/web-setup` warns the token lacks the `workflow` scope, GitHub can reject pushes that change workflow files; fix with `gh auth refresh -s workflow` — [web-quickstart](https://code.claude.com/docs/en/web-quickstart.md) [official docs]. A 403 on `.github/workflows/` pushes was also reported in #61189 — [search summary only](https://claudeissues.com/issue/61189-bug-claude-code-on-the-web-git-push-and-github-mcp-refuse-changes-under-github-w)
- Team/Enterprise: an Owner must turn on the GitHub connector at Organization settings > Connectors, else sign-in shows "GitHub access is required for Claude Code cloud sessions" — [web-quickstart](https://code.claude.com/docs/en/web-quickstart.md) [official docs]
- SSO orgs, ZDR orgs and the Owner-of-both requirement for linking: [search summary only: claude.com/docs configure-github and support articles](https://claude.com/docs/claude-tag/admins/configure-github) (this was a Claude Tag admin page; applicability to cloud sessions not verified)

### Inferences
- The only repeatable "real" fix is: make sure Claude appears under Installed GitHub Apps with the repo in its repository access, then start a brand-new session. Evidence is thin (one detailed commenter plus official docs), so treat as likely, not proven.
- Everything else users did was a bypass (PAT, bundle, patch, local push).

### Gaps
- No reporter explicitly wrote "installing the app fixed it" in any issue I read.
- Repo-level fixes (Only select repositories, org approval, rename/case) have no community confirmation I could find.

## 3. Known Anthropic-side bugs, outages, labels, and status

### Takeaway
There is a large, mostly auto-closed cluster of reports with no Anthropic root-cause statement. Maintainers consolidated duplicates into #77482, which is still open. No status.claude.com incident specific to cloud-session git push was found.

### Cited Findings
- Canonical issue: #77482 "[BUG] GitHub push permission (403) in Claude Code Remote session - read only despite repo being added as source"; opened Jul 14 2026; OPEN; labels `bug`, `area:claude-code-web`, `area:cowork`, `github-integration`, `platform:web`; bcherny closed five issues as duplicates on Aug 15 2026 (#80515, #79050, #82125, #80655, #80766); another closed as dup Oct 11 (#88713); an Anthropic account (bpasero-ant) added labels Nov 20 2026 with no written response; no fixed release — [#77482](https://github.com/anthropics/claude-code/issues/77482) [issue-page]
- Closed-by-bot, no fix: #57009 (opened May 7, closed stale Jun 8; 8 thumbs-up), #81282 (opened Jul 26, closed not planned Sep 6), #80704 (Jul 23, closed Sep 6), #82579 (Jul 30, closed Sep 6), #85478 (Aug 10, closed Sep 10), #88333 (Aug 20, closed Oct 12), #78122 (Jul 16, closed Sep 3), #84665 (Aug 6, closed Sep 8) — [issue pages as linked above] [issue-page]
- Dup-closed, no fix: #78761 (dup of #18467), #57829 (dup of #57356) — [#78761](https://github.com/anthropics/claude-code/issues/78761), [#57829](https://github.com/anthropics/claude-code/issues/57829) [issue-page]
- Labels seen on these: `bug`, `area:auth`, `area:claude-code-web`, `platform:web`, `area:cowork`, `github-integration`, `regression`, `stale`, `duplicate` [issue-page]
- Still-open Nov 2026 cluster labelled `[GitHub integration]`: a search of "GitHub access" claude.ai/code returned 103 results, with entries such as #113088, #113039, #112259, #111345, #110807, #110296, #109119, #108727, #108503, #107954 (org shows "Needs reconnecting" although app installed); all open at fetch time except #107666 (closed duplicate Nov 20) — [GitHub issue search page](https://github.com/anthropics/claude-code/issues?q=is%3Aissue+%22GitHub+access%22+claude.ai%2Fcode) [issue-page, titles only, individual issues not opened]
- Regression onset: #81282 says push worked through 2026-07-24 and failed after; versions cited 2.1.211–2.1.226 across Jul–Aug reports. No Anthropic confirmation that anything shipped on that date.
- status.claude.com: no incident specific to cloud-session git push surfaced. Search returned "Elevated errors on Claude Code and Claude Cowork" (Aug 28 2026, resolved, upstream cloud provider), and "Claude Tag seeing elevated GitHub operation failures" (Jul 6 2026, via pulsetic mirror) — [search summary only: status.claude.com results](https://status.claude.com/incidents/3tyq3gbfj0k6). The docs tell users with session-creation failures to check status.claude.com — [official docs](https://code.claude.com/docs/en/claude-code-on-the-web).

### Inferences
- Because the cluster survives from May to Nov 2026 under repeated closures, it is better described as a recurring product-state problem (OAuth grant without App installation, and a proxy/credential-minting path) than a single outage.
- Anthropic's only visible action is label triage and duplicate consolidation, with no public statement of cause.

### Gaps
- No fixed-in release or maintainer explanation found for any of these.
- I did not open the status.claude.com incident pages; they are unverified.
- Issues #77482 duplicates #80515, #82125, #88713, #57356, #18467 were not opened.

## 4. Is the "Cloud sessions only" label on the GitHub App entry explained?

### Takeaway
No page I fetched or searched contains that phrase. I cannot say what it officially means.

### Cited Findings
- A search for the exact phrase "Cloud sessions only" returned only generic cloud-session docs, none containing it — [search summary only](https://code.claude.com/docs/en/claude-code-on-the-web)
- What the docs do state about CLI vs cloud: GitHub access for cloud sessions comes via the Claude GitHub App or `/web-setup`; the local CLI uses the user's own git credentials; in hosted environments the credential stays on Anthropic's servers and the VM only talks to a GitHub proxy; Auto-fix and Projects require the App to be installed per repo — [official docs: claude-code-on-the-web](https://code.claude.com/docs/en/claude-code-on-the-web) [official docs]
- Local sessions do not require GitHub at all; the comparison table lists "Requires GitHub: No" for local sessions — [web-quickstart](https://code.claude.com/docs/en/web-quickstart.md) [official docs]
- Reporters note that local Claude Code pushes fine with their own credentials while web sessions 403 — [#85478](https://github.com/anthropics/claude-code/issues/85478), [#80766](https://github.com/anthropics/claude-code/issues/80766) [issue-page]

### Inferences
- The label plausibly means the connection is used only by cloud sessions and gives nothing to the local CLI, which is consistent with the docs above. That is my reading, not a documented definition.

### Gaps
- No documentation or community post explaining the label verbatim.

## 5. Related symptoms: "already attached", anonymous clone works but push fails, "Connected and App Installed" but push fails

### Takeaway
"Already attached" appears as `status: already_present` from `add_repo`, which does not provision credentials. Read-works/push-fails is the dominant pattern. "Connected + installed but still failing" is reported (#108727, #107954) with no fix.

### Cited Findings
- `add_repo` returned `{"status":"appended"}` then `git clone` failed with `fatal: could not read Username for 'https://github.com': No such device or address`; re-calling `add_repo` returned `status: already_present` and did not provision credentials; no GitHub token in the environment; closed not planned by bot Sep 8 — [#84665](https://github.com/anthropics/claude-code/issues/84665) [issue-page, no fix]
- Public repo reads succeed regardless of integration, so "clone works" does not prove authorization — [#82579](https://github.com/anthropics/claude-code/issues/82579) (analysis section, inference by the page summarizer) [issue-page]
- Read-only attach of a public repo with `access:"read"` reported as attaching nothing, pointing to `access:"push"`; related titles #102320 and #81715 (ultraplan session hallucinating a non-existent add_repo tool) — [search summary only](https://claudeissues.com/issue/102320-bug-no-way-to-attach-a-public-repository-for-read-only-api-access-read-is-gated)
- Cowork sessions: "Use add_repo" 403 but no `add_repo` tool exists (#111345, #110125, #108503, #107621) [issue-page titles only: GitHub issue search page above]
- App installed yet shown "Needs reconnecting" or "isn't connected": #107954, #108727, both open [issue-page]
- Wrong-account install state: #108727 reporter tried "Install on another account" twice, Configure → Save; no effect [issue-page]
- Repo recreated under the same name stays read-only: #76547 [issue-page]
- Official docs: disconnecting GitHub at claude.ai/customize/connectors deletes the credentials cloud sessions use — [web-quickstart](https://code.claude.com/docs/en/web-quickstart.md) [official docs]

### Inferences
- A session that is already created keeps whatever credential it was minted with (per the basilevs comment), so a fix on the GitHub side needs a new session to take effect.

### Gaps
- No report found for the exact "Repository not found" attach-step error, `installations/select_target` URL, or a case-sensitivity/rename fix.

## 6. Workarounds users used when push stayed blocked

### Takeaway
Users bypassed the cloud push path: local bundle/patch, PAT push, teleport, manual commit. The Claude Code GitHub Action with @claude was not reported as a workaround in any issue I read.

### Cited Findings
- `git bundle` pushed from the user's own machine — [#80655](https://github.com/anthropics/claude-code/issues/80655), [#85478](https://github.com/anthropics/claude-code/issues/85478) [issue-page, reporter-confirmed]
- `git format-patch` applied locally — [#85478](https://github.com/anthropics/claude-code/issues/85478) [issue-page]
- Fine-grained PAT scoped to the repo, pushed manually or embedded in a push URL — [#57009](https://github.com/anthropics/claude-code/issues/57009), [#81282](https://github.com/anthropics/claude-code/issues/81282) [issue-page, reporter-confirmed]
- Teleport the cloud session to the local CLI: `claude --teleport` (requires the branch to be pushed to the remote, so it does not help if the push itself is blocked; the local copy keeps the session context and can then push with local credentials) — [official docs](https://code.claude.com/docs/en/claude-code-on-the-web) [official docs; not reported as a workaround by any issue author]
- Local sessions push fine with the user's own credentials — [#85478](https://github.com/anthropics/claude-code/issues/85478), [#80766](https://github.com/anthropics/claude-code/issues/80766) [issue-page]
- Manual commit of an exported archive (design-handoff case) — [#84665](https://github.com/anthropics/claude-code/issues/84665) [issue-page]
- `/web-setup` to send the `gh` token (official docs alternative to GitHub App) — [web-quickstart](https://code.claude.com/docs/en/web-quickstart.md) [official docs; no community confirmation]

### Inferences
- Bundle or patch export followed by a local push is the lowest-risk bypass because no credential enters the session transcript.

### Gaps
- No issue mentioned committing via the GitHub web UI or using the Claude Code GitHub Action with @claude as a workaround.
- Reddit, HN, Stack Overflow, Discord and blog accounts: none found.
