# Signature Lab RC43.1 · private staging

**Unsigned candidate. Hold public release.** This package does not publish to GitHub or change your site. Do not upload the source ZIP, QA files, logs or test evidence to a website.

## Check the download

Compare the ZIP SHA-256 with the value in the separate RC43.1 qualification report. Extract into a fresh directory. From that directory run `shasum -a 256 -c SHA256SUMS.txt` on macOS or `sha256sum -c SHA256SUMS.txt` on Linux. All three entries must pass. These hashes detect differences. They do not authenticate the publisher.

| File | Purpose |
| --- | --- |
| index.html | Public-facing introduction and links |
| Signature-Lab-RC43.1.html | Standalone offline app |
| SHA256SUMS.txt | Checksums for both HTML pages and release.json |
| release.json | Build identity, source digest and HTML hashes |
| verification-summary.json | Internal QA evidence, keep off the site |
| DEPLOYMENT.md | This guide, keep off the site |

## Stage and check

1. Place the first four files together in a fresh, private HTTPS directory on an isolated origin. Preserve names and bytes. Use index.html as the default. Keep the existing site unchanged. The application needs no backend, package install or database.
2. Serve the HTML as UTF-8 text/html. Keep normal navigation to the app enabled. The download link uses the browser download attribute. Avoid attachment-only headers for the app. Preserve the embedded content security policies. Do not add analytics, third-party scripts, a service worker, automatic HTML optimization, injected markup or an iframe.
3. Check that the top action and **Test my signer** open wallet setup. Both **View recorded example** actions should show the example and leave the count at zero. Verify the GitHub destination. The link refers to the project repository and cannot authenticate this build.
4. Save both downloads in a clean browser. Fetch both hosted HTML files and release.json, then verify the hosted copies against the local manifest. Stop if any byte differs. For offline use open the verified standalone HTML. Opening index.html directly from disk may navigate to the adjacent app instead of downloading it.
5. Check the target phones and desktop browsers on staging, including camera permission, denial, recovery and file import. Use only disposable test data. Never load a funded wallet or overwrite an existing one.
6. Keep the previous accepted directory intact for rollback. Revert the staging route to it if links, responses, camera operation or integrity checks fail. Never mix versions in the same live directory.

## Before public use

The software checks include 36 signer returns. Twelve Krux and Specter files retain metadata warnings despite matching signatures. Hardware, native mobile browsers, physical camera transfer, hosted bytes, independent review and publisher signatures remain outstanding. Review the source package’s FIRMWARE.md and PUBLISHING.md. A public release needs its own signed files, matching GitHub release links and acceptance evidence.
