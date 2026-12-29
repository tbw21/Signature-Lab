# Before public release

**Keep RC43.1 for private use.** Nothing in this package changes a site or publishes to GitHub. Do not relabel or sign this unsigned file for distribution.

1. Complete independent review of the source, dependencies, license notices and upgrade process. Independently verify the six inherited bundles, their upstream build and publisher. The RC43 static comparison found 968 matching declarations after variable normalization. The source license file includes a conservative reference inventory. Establish the exact shipping components and include the applicable notices with public downloads and hosting. The pako comparison is recorded separately. The embedded Alpine version string alone cannot establish provenance.
2. Complete the physical worksheet for each advertised device, version and transport. Check whether physical returns explain the same 31 field differences as the 12 software returns. Preserve both the independent signature result and file review. Exercise native mobile camera permission, denial, retry, repeated scans, screen rotation, focus and low-end performance. Document unsupported cases.
3. Close remaining historical gaps, including non-equivalent static checks, unexecuted fault cases and the isolated release-tools fixture. Use the separate RC43.1 qualification report for the archived RC43 job ledger. Freeze a distinct release version, source archive and both HTML pages with SHA-256. Run the entire required campaign on those exact bytes and require independent clean rebuilds. Changes require a new freeze and qualification.
4. Sign the release tag, exact HTML pages, source ZIP and checksum manifest using the owner's release process. Publish a verified primary fingerprint independently. Keep private keys outside this repository, website and test environment. Provide immutable links to that exact tag, downloadable HTML, signature, checksums and source alongside the [repository](https://github.com/tbw21/Signature-Lab).
5. Host the same HTML bytes on a dedicated HTTPS origin. Link from the main site. Avoid CMS injection, analytics, third-party scripts, service workers, HTML rewriting and iframes. Use versioned paths, a separate download response if needed and no caching for any mutable release selector. Keep the last accepted signed version for rollback. Deploy and verify on staging before public access.

Suggested HTTP response headers for the interactive page follow. The HTTP framing directive complements the embedded policy. See [MDN framing guidance](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors).

    Content-Type: text/html; charset=utf-8
    Content-Security-Policy: frame-ancestors 'none'
    Permissions-Policy: camera=(self), microphone=(), geolocation=()
    Referrer-Policy: no-referrer
    X-Content-Type-Options: nosniff

The embedded policy pins the inline script digest and restricts connections, workers and child frames. Alpine expressions still require unsafe-eval and inline styles remain allowed. Evaluate that residual risk independently. An HTML file served by a compromised origin could change its own policy. A hosting assertion or a hash shown by the page cannot authenticate that page.

## Verify the signed release independently

Use a trusted copy of the verifier and an isolated public keyring containing the independently authenticated release key. Supply the primary fingerprint obtained through a separate trusted channel. Save a fresh copy from the deployed URL to HOSTED and compare it with the signed release HTML. The tool performs no download. Verify the source ZIP and checksum manifest separately with their own detached signatures.

    python3 -B tools/verify_download.py "$RELEASE_HTML" "$DETACHED_SIGNATURE" --fingerprint "$PRIMARY_FINGERPRINT" --hosted "$HOSTED"

Confirm the response headers on the final URL, inspect actual network traffic, run browser and camera tests on that origin and verify every download against its signed counterpart. If bytes differ, the signature fails or a required acceptance result is absent, keep the release offline. Test rollback and repeat the independent check after promotion. Do not request real wallet material or upload evidence to the site.
