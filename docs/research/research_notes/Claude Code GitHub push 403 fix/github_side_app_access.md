# GitHub-side mechanics: why an installed GitHub App (the "Claude" app) may lack access to one repository (403)

**Evidence quality warning (read first).** `docs.github.com` could NOT be fetched from this session: every WebFetch failed with `getaddrinfo ENOTFOUND docs.github.com` (host outside the session's allowed network domains). All findings below come from WebSearch result summaries restricted to `docs.github.com` (the URLs cited are the docs pages the search surfaced, but I did not read the pages themselves). Quoted phrases are from the search summaries, which paraphrase or quote the docs; treat exact UI wording as "reported by search summary, unverified against the page". Items marked **[NOT FOUND]** or **[OWN KNOWLEDGE, UNVERIFIED]** were not supported by any source. To upgrade this note, add `docs.github.com` to the session's allowed hosts and re-fetch the pages listed in "Pages to re-fetch" at the bottom. Nothing here was specifically researched about the "Claude" app's own permission manifest (https://github.com/apps/claude was not fetched).

---

## 1. Installation repository access (All vs Only select), UI paths, new repos, propagation

### Takeaway
An installation has its own per-account repository list. If the Claude app is installed with "Only select repositories", any repo not on that list is invisible to it and returns an access error, even though the app "shows as installed" on the account. The fix is in Settings → Applications → Configure → Repository access.

### Cited Findings
- Personal account path (search summary of docs): click profile picture → Settings → under "Integrations" click Applications → next to the GitHub App click Configure. — [Reviewing and modifying installed GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps) (search summary only, not fetched)
- On the Configure page, under "Repository access", choose "All repositories" or "Only select repositories"; for the latter, pick repositories from a dropdown. — [Reviewing and modifying installed GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps) (search summary only)
- Organization installations: org owners can change repository access for an app installed on their org; repository administrators can also add their repositories to an existing installation "regardless of the app's permissions". The Configure button is reached from the organization's settings. — [Reviewing and modifying installed GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps) (search summary only)
- The Enterprise Cloud variant of the page gives different navigation for organizations (a "Settings > GitHub Apps" route was reported by the summary) and an "Installed Apps" tab for enterprises. Exact org label was not confirmed. — [Reviewing and modifying installed GitHub Apps (Enterprise Cloud)](https://docs.github.com/en/enterprise-cloud@latest/apps/using-github-apps/reviewing-and-modifying-installed-github-apps) (search summary only)
- Org owners can also use the REST API to view GitHub Apps installed on their organization, with the permissions and repository access granted to each. — [Reviewing GitHub Apps installed in your organization](https://docs.github.com/en/organizations/managing-programmatic-access-to-your-organization/reviewing-github-apps-installed-in-your-organization) (search summary only)
- Docs text reported: "If the GitHub App creates any repositories later, the app will automatically be granted access to those repositories as well." This applies to repositories the APP creates; the same sentence appears in the third-party install page. — [Reviewing and modifying installed GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps); [Installing a GitHub App from a third party](https://docs.github.com/en/apps/using-github-apps/installing-a-github-app-from-a-third-party) (search summaries only)
- REST: installation tokens can be scoped to a list of repository IDs, and installation repository endpoints identify repos by numeric `repository_id`. A user-token endpoint lists installations the user can access and a related endpoint lists repos the user can access within an installation. — [REST API endpoints for GitHub App installations](https://docs.github.com/en/rest/apps/installations); [REST API endpoints for GitHub Apps](https://docs.github.com/en/rest/apps/apps) (search summaries only)

### Inferences
- Under "Only select repositories", a repository the user creates AFTER installation is most plausibly NOT auto-included (the only auto-grant documented is for repos created by the app). This is an inference from absence; the search explicitly found no doc sentence on user-created repos. Verify by looking at the Configure page's repo list.
- "Installed" on the Applications page says nothing about which repositories are in scope; the Repository access section is the check.

### Gaps
- **[NOT FOUND]** Propagation delay for adding/removing a repository on an installation. No doc statement located. Practically, a new installation token (tokens last 1 hour per [Generating an installation access token](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app), search summary) may be needed; whether an existing token's repo scope updates immediately was not documented in anything I saw.
- Exact org-owner UI label (org Settings → "GitHub Apps" vs "Installed GitHub Apps") not confirmed on the non-Enterprise page.
- Whether a user-created repo under "All repositories" is included automatically: **[NOT FOUND]** in these results (the name "All repositories" implies yes; unverified).

---

## 2. Authorization (user-to-server) vs installation; permission updates

### Takeaway
Two separate records exist: an installation (per account, repo list, app-level permissions) and a user authorization (per user, "Authorized GitHub Apps"). A user-to-server token only reaches what BOTH the user and the app can reach, so authorizing without the repo being in the installation still yields no access. Pending (unaccepted) permission updates leave OLD permissions in force.

### Cited Findings
- A GitHub App user access token only has permissions that both the user and the app have; example in docs: app has access to repos A and B, user to B and C, token reaches only B. Installation access tokens depend only on the app's permissions. — [Generating a user access token for a GitHub App](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-a-user-access-token-for-a-github-app); [Best practices for creating a GitHub App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/best-practices-for-creating-a-github-app) (search summaries only)
- Revoking an authorization is under Settings → Applications → "Authorized GitHub Apps" tab and does NOT uninstall the app. — [Reviewing and revoking authorization of GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-revoking-authorization-of-github-apps) (search summary only)
- Uninstalling removes app access to that account's resources only; the app may still be authorized to act on your behalf elsewhere. — [Reviewing and modifying installed GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps) (search summary only)
- Permission updates: an updated permission request does nothing until the account owner accepts; old permissions stay in place until then. For repository/organization permissions, each account where the app is installed must approve; for account permissions, each user who authorized the app must approve. GitHub emails owners/users. Reported button flow: link saying the app is requesting different permissions → "Review request" → "Accept new permissions" (the summary noted this tutorial page is older so labels may have changed). — [Approving updated permissions for a GitHub App](https://docs.github.com/en/apps/using-github-apps/approving-updated-permissions-for-a-github-app) (search summary only)
- Adding repository permissions for the first time cannot be auto-accepted: each org owner must approve so they can choose repositories. Removing permissions takes effect immediately. Webhook `installation` event action `new_permissions_accepted` reports acceptance. — [Approving updated permissions for a GitHub App](https://docs.github.com/en/apps/using-github-apps/approving-updated-permissions-for-a-github-app); [Choosing permissions for a GitHub App](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/choosing-permissions-for-a-github-app) (search summaries only)
- Permissions needed per endpoint (e.g. Contents write for pushes/refs) are enumerated in [Permissions required for GitHub Apps](https://docs.github.com/en/rest/authentication/permissions-required-for-github-apps) (surfaced by search; content not read). A "Resource not accessible by integration" 403 is documented as typically meaning a GitHub App or fine-grained PAT lacks needed permissions; the `X-Accepted-GitHub-Permissions` response header lists what the endpoint requires. — [Troubleshooting the REST API](https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api) (search summary only)
- Commits that add/modify files under `.github/workflows/` require the token to be authorized to modify workflows or the request can 403/404 (stated for the releases endpoint; likely analogous for pushes, unverified). — [REST API endpoints for releases](https://docs.github.com/en/rest/releases/releases) (search summary only)

### Inferences
- If the Claude app's manifest was updated to request additional permissions, and the user never clicked "Accept new permissions", the app keeps the old permission set; a push needing Contents: write would 403 even though the app is installed. Check the installation page for a banner about requested permissions.
- A repo-specific 403 while others work points at the repository list (section 1), not the permission set (permissions are per-installation, not per-repo).

### Gaps
- Exact permission set of the Claude app not researched.
- Whether the Claude Code cloud flow uses installation tokens or user-to-server tokens: not researched (outside GitHub-doc scope).

---

## 3. Personal vs org installations, approval, restrictions, SAML SSO, suspension

### Takeaway
An installation is per account; "installed on my personal account" does not cover org-owned repos, and an org may require owner approval, third-party restrictions, or SSO authorization. A suspended installation blocks API and webhooks for that account.

### Cited Findings
- Suspend keeps the app installed but blocks its access to the account's resources (Settings → Applications → Configure → "Suspend" / "Unsuspend"). If the app OWNER suspended it, the account owner cannot unsuspend. — [Reviewing and modifying installed GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps); [Suspending a GitHub App installation](https://docs.github.com/en/developers/apps/managing-github-apps/suspending-a-github-app-installation) (search summaries only)
- When suspended, the app's access to the GitHub API and webhook events is blocked for that account. — [REST API endpoints for GitHub Apps](https://docs.github.com/en/rest/apps/apps) (search summary only)
- SAML SSO: for OAuth apps and GitHub Apps you must first establish an SSO session with the org (e.g. github.com/orgs/ORG/sso), then authorize the app; without an active SSO session you cannot request or install the app for that org. After SAML is enabled, existing OAuth/GitHub App authorizations may need to be revoked from "Authorized GitHub Apps"/"Authorized OAuth apps" and reauthorized after authenticating to the org. — [SAML and GitHub Apps](https://docs.github.com/en/enterprise-cloud@latest/apps/using-github-apps/saml-and-github-apps); [Authorizing an app for single sign-on](https://docs.github.com/en/enterprise-cloud@latest/authentication/authenticating-with-single-sign-on/authorizing-an-app-for-single-sign-on) (search summaries only)
- PAT 403s under SSO include an `X-GitHub-SSO` header with an authorization URL (expires in one hour). — [Authenticating to the REST API](https://docs.github.com/en/rest/authentication/authenticating-to-the-rest-api) (search summary only)
- OAuth app restrictions: if an org restricts OAuth app access and does not approve the app, it only reaches public org resources; owners approve under OAuth app policy settings. — [Approving OAuth apps for your organization](https://docs.github.com/en/enterprise-cloud@latest/organizations/managing-oauth-access-to-your-organizations-data/approving-oauth-apps-for-your-organization); [Authorizing OAuth apps](https://docs.github.com/en/apps/oauth-apps/using-oauth-apps/authorizing-oauth-apps) (search summaries only). Note this is the OAuth-app policy; whether it governs GitHub App installations is not established by what I saw.
- GitHub docs state access tokens created by apps are automatically authorized for SAML SSO (so installation tokens generally need no separate SSO step; user-to-server tokens depend on the user's SSO session). — [Authenticating to the REST API](https://docs.github.com/en/rest/authentication/authenticating-to-the-rest-api) (search summary, wording paraphrased)

### Inferences
- The classic personal-account symptom "app shows installed but repo 403s" has three docs-grounded candidates: repo not in the installation list; installation suspended; owner never accepted updated permissions. If the repo is org-owned, the installation on the personal account is irrelevant: a separate installation on the org is required.

### Gaps
- Exact org-level UI path for "Third-party access" / app approval for GitHub Apps not confirmed.
- Whether installing a GitHub App on an org needs owner approval when installed by a non-owner (an "install request"): **[NOT FOUND]**; **[OWN KNOWLEDGE, UNVERIFIED]**: non-owner members can request, owners approve.

---

## 4. Renames, transfers, case sensitivity

### Takeaway
Installation APIs key repositories by numeric repository ID, which suggests access survives a rename, but I found no doc sentence confirming it. Name-based string matching in tooling is the likelier failure point.

### Cited Findings
- On rename, issues, wikis, stars, followers are redirected and git clone/fetch/push to the old URL keep working. Redirects break if a new repo is later created under the old name; GitHub Actions references to a renamed repo are not redirected ("repository not found"). Transferring a Marketplace-listed repo or one with heavy clone/Actions usage permanently retires the owner/name. — [Renaming a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/renaming-a-repository); [Transferring a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/transferring-a-repository) (search summaries only)
- Installation endpoints and installation-token scoping use `repository_id`, not names. — [REST API endpoints for GitHub App installations](https://docs.github.com/en/rest/apps/installations); [Endpoints available for GitHub App installation access tokens](https://docs.github.com/en/rest/authentication/endpoints-available-for-github-app-installation-access-tokens) (search summaries only)
- [Username reference](https://docs.github.com/en/account-and-profile/reference/username-reference) surfaced for the case question; no case-sensitivity content was reported.

### Inferences
- A tool that stores "Owner/Repo" and compares it case-sensitively against the API's canonical `full_name` could mis-match even though GitHub itself resolves names case-insensitively. This is a general tooling inference, not documented.
- Redirects apply to git operations, but a redirect is not a permission grant; a transferred repo moving to a different owner would need that owner's installation. (Inference.)

### Gaps
- **[NOT FOUND]** Doc statement that an installation's repo access persists across rename/transfer. **[OWN KNOWLEDGE, UNVERIFIED]**: after a transfer to a different account the installation does not follow it.
- **[NOT FOUND]** Doc statement that repo names are case-insensitive (commonly known; not cited).

---

## 5. Branch protection / rulesets vs installation 403; error formats

### Takeaway
Rulesets let you add GitHub Apps to a "Bypass list", and a ruleset-blocked push records in Rule Insights. I could not find doc-quoted error text distinguishing a ruleset rejection from an installation 403.

### Cited Findings
- Bypass lists accept roles, teams, or GitHub Apps; configured in the ruleset's "Bypass list"; option "For pull requests only" lets an actor bypass only via PR. — [Creating rulesets for a repository](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository); [Managing rulesets for a repository](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/managing-rulesets-for-a-repository) (search summaries only)
- Blocked/bypassed actions are recorded on the ruleset's Rule Insights page (search-summary claim). — [Managing rulesets for a repository](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/managing-rulesets-for-a-repository)
- Available rules (restrict creations, require status checks, etc.) are listed in [Available rules for rulesets](https://docs.github.com/en/enterprise-cloud@latest/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) (surfaced; content not read). Org-level rulesets: [Creating rulesets for repositories in your organization](https://docs.github.com/en/organizations/managing-organization-settings/creating-rulesets-for-repositories-in-your-organization).
- API-level permission 403 message documented: "Resource not accessible by integration" (GitHub App) / "Resource not accessible by personal access token" (fine-grained PAT). — [Troubleshooting the REST API](https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api) (search summary only)

### Inferences
- **[OWN KNOWLEDGE, UNVERIFIED]** Git-over-HTTPS push rejections from rules typically print `remote: error: GH013: Repository rule violations found` (rulesets) or `GH006: Protected branch update failed` (classic protection), with a rule list, whereas an installation/permission failure prints `remote: Permission to OWNER/REPO.git denied to ...` + `fatal: unable to access ...: The requested URL returned error: 403` or an API JSON `{"message":"Resource not accessible by integration"}`. Not confirmed from docs in this session.
- A repo-specific 403 where other repos work, and no GH013 text, points to installation scope rather than rules.

### Gaps
- Exact error strings from docs: **[NOT FOUND]**; the search explicitly reported no doc text for them.

---

## 6. Verifying write access in the GitHub UI (repo list, deliveries, logs)

### Takeaway
Check the installation Configure page (repo list, permissions, suspended state), the account security log / org audit log, and (for app owners only) webhook delivery history.

### Cited Findings
- Installation Configure page shows Repository access, permissions, and Suspend/Uninstall controls (see sections 1 and 3). — [Reviewing and modifying installed GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps) (search summary only)
- Security log events and org audit log events pages exist and list events for app installation changes: [Security log events](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/security-log-events); [Audit log events for your organization](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/audit-log-events-for-your-organization) (surfaced by search; specific event names such as installation repository add/remove were NOT read).
- REST can list installations and repos accessible to a user token (`GET /user/installations`, `GET /user/installations/{id}/repositories`), as summarized from [REST API endpoints for GitHub Apps](https://docs.github.com/en/rest/apps/apps) (endpoint paths are my paraphrase of the summary; unverified).

### Inferences
- A user can self-verify by checking whether the target repo appears in the Configure page's selected-repositories list, then looking in Settings → Security log (personal) for `integration_installation`-style events. Event names unverified.

### Gaps
- **[NOT FOUND]** "Recent deliveries" guidance: this is an app-OWNER view (the app's Advanced settings), so an end user of a third-party app (like Claude) likely cannot see it; the search did not confirm this.
- Specific security-log event names for repository add/remove on installations not confirmed.

---

## 7. Fallbacks: fine-grained PAT and deploy key (context only)

### Takeaway
A deploy key is the narrowest git-only option (one repo, no API, no expiry); a fine-grained PAT is scoped and expiring but tied to a person; GitHub steers toward GitHub Apps for automation.

### Cited Findings
- Fine-grained token: limited to one user or org, optionally specific repos; tied to the creating user and inactive if the user loses access; default expiry 30 days; org max-lifetime policy default 366 days. — [Managing your personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) (search summary only)
- Fine-grained tokens have documented gaps (e.g. Packages, Checks API per the summary). — same source
- Deploy key: SSH key granting access to a single repository; read-only by default, write optional; Git-only (no REST/GraphQL); not tied to a user; no expiry; usually no passphrase. — [Managing deploy keys](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys) (search summary only)
- Managing deploy keys via API with a fine-grained token needs Administration (write). — [REST API endpoints for deploy keys](https://docs.github.com/en/rest/deploy-keys/deploy-keys) (search summary only)
- Installation access tokens are described as tightly scoped and expire after 1 hour. — [Deciding when to build a GitHub App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app); [GitHub credential types reference](https://docs.github.com/en/organizations/managing-programmatic-access-to-your-organization/github-credential-types) (search summaries only)

### Inferences
- For a one-repo push fallback, a deploy key with write access avoids org/SSO complexity but gives broad repo power and cannot create PRs via API; a fine-grained PAT limited to the one repo with Contents write (and Pull requests write) covers PRs but is personal and expires.

### Gaps
- None material for fallback context.

---

## Verification checklist (user-facing, docs-grounded where cited)
1. github.com → profile picture → Settings → Applications (under "Integrations") → "Installed GitHub Apps" tab → Configure next to Claude. Confirm: not Suspended; "Repository access" is "All repositories", or the target repo is listed under "Only select repositories"; add it and Save. (Sections 1, 3)
2. Look for a pending "requesting different permissions" notice → "Review request" → "Accept new permissions". (Section 2)
3. If the repo belongs to an org, repeat on the org's installed-apps settings (owner needed; label unconfirmed) and check SSO authorization. (Section 3)
4. Confirm the repo's current owner/name (rename/transfer) and that the tool uses the canonical name. (Section 4)
5. Read the push error: ruleset/protection text vs bare 403 / "Resource not accessible by integration". (Section 5)

## Pages to re-fetch once docs.github.com is allowed
- https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps
- https://docs.github.com/en/apps/using-github-apps/approving-updated-permissions-for-a-github-app
- https://docs.github.com/en/apps/using-github-apps/reviewing-and-revoking-authorization-of-github-apps
- https://docs.github.com/en/enterprise-cloud@latest/apps/using-github-apps/saml-and-github-apps
- https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api
- https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/security-log-events
