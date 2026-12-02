# WhatsMeow staging updates

The daily run at 03:17 WIB checks Go Proxy for a newer WhatsMeow version. When enabled, it opens or updates one PR from `automation/whatsmeow-staging` to `staging`. A manual run only reports the candidate.

## One-time setup

1. Merge the workflows into `main`, then create `staging` from that commit.
2. Create a private GitHub App installed only on this repository, with **Contents** and **Pull requests** set to **Read and write**. Store its client ID as `WHATSMEOW_APP_CLIENT_ID` and its private key as `WHATSMEOW_APP_PRIVATE_KEY` in the `whatsmeow-updater` Actions environment. Restrict the environment to `main`; do not require a deployment approval.
3. Enable **Allow auto-merge** and **Allow squash merging**. Add an active ruleset for `refs/heads/staging` with no bypass for the App: require a pull request, require the `Staging validation` check from GitHub Actions, and require the branch to be up to date before merging. Do not require a human approval for staging. The check is registered by the first push to `staging`.
4. Set the repository variable `WHATSMEOW_STAGING_UPDATES` to `true`. Leave it unset to keep reporting only.
5. Point a separate staging Watchtower deployment at `ghcr.io/hilmi-raif/reminder-in:staging`. Use separate data and WhatsApp sessions; do not reuse production volumes.

Verify the first `schedule` run creates the PR, the PR passes `Staging validation` (Go tests and Docker builds for amd64 and arm64), and the merge triggers `Staging Image` to publish `:staging`. Compare the published digest with the digest running on staging. No step updates `:latest`.

To pause updates, unset `WHATSMEOW_STAGING_UPDATES` and disable auto-merge on any open bot PR; unsetting the variable does not cancel an auto-merge already queued in GitHub.
