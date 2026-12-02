# WhatsMeow updates

The daily run at 03:17 WIB checks Go Proxy for a newer WhatsMeow version. When enabled, it opens or updates one PR from `automation/whatsmeow` to `main`.

## One-time setup

1. Put both workflows on `main`. Use a test PR to verify the `Go tests and Docker build` check, including the amd64 and arm64 builds.
2. Install a private GitHub App on this repository only, with **Contents** and **Pull requests** set to **Read and write**. Set `WHATSMEOW_APP_CLIENT_ID` and `WHATSMEOW_APP_PRIVATE_KEY` in the `whatsmeow-updater` Actions environment, restricted to `main` with no deployment approval.
3. Enable **Allow auto-merge** and **Allow squash merging**. Add an active ruleset for `main`: require a pull request, require `Go tests and Docker build` from GitHub Actions, and require the branch to be up to date. Do not give the App a bypass or require human approval if its PRs must merge unattended.
4. Set the repository variable `WHATSMEOW_AUTO_UPDATES` to `true` only when ready for automatic production publishing. CI then publishes `:latest` and `:sha-<commit>` on successful pushes to `main`. Version tags still create GitHub releases and versioned images, but no longer replace `:latest` while automation is enabled.

Verify that the first scheduled run opens the PR, the required check passes, and the merge triggers the image publish job. Compare the published `:latest` digest with the digest deployed by Watchtower.

To pause, unset `WHATSMEOW_AUTO_UPDATES`, disable auto-merge on any open updater PR, and cancel any in-progress publish run that should not finish. The variable does not cancel existing runs or an auto-merge already queued.
