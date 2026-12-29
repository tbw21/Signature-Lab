# Signature Lab RC43.1

**Unsigned candidate · 0.20.17-rc43.1 · 27 December 2026**

Open `dist/index.html` for the introduction, or `dist/Signature-Lab-RC43.1.html` for the self-contained app. The recorded example runs without a signer. The GitHub link goes to the project repository. There is no signed RC43.1 release.

Use only the generated disposable test wallet. Never enter real recovery words, overwrite a working wallet or fund a test address. Use a dedicated test device or confirm that your signer supports a temporary wallet. Stop if anything is unclear. Compare every output, amount, fee and warning on the device before confirming. The screen check is self-reported. A matching signature cannot certify firmware, the physical device or future transactions.

## What changed

The app and landing page now display the version without the old uppercase build label. Numbered run markers use RUN. The example labels read Example data, Sample transaction and Review. Ordinary instructions, wallet safety language and publication warnings remain.

All 34 source paths remain. Twenty-two of the 24 JavaScript files and all six stylesheets match RC43 byte for byte. The only JavaScript edits are the version and two instances of an internal failure identifier, now REFERENCE_SELF_CHECK. External tools interpreting that specific error code should use the new name. All signature, transaction, warning and confirmation rules remain. See [preservation.json](preservation.json) for the comparison.

## Rebuild or repackage

From the extracted source directory, use Python 3.10+ without optimization and a UTF-8 environment. The build and packaging tools use only the standard library. Run the initial manifest check before any edits. On macOS use `shasum -a 256 -c` in place of `sha256sum -c`.

```sh
sha256sum -c SHA256SUMS.txt
python3 -B build.py
python3 -B tools/verify_output.py dist/Signature-Lab-RC43.1.html
(cd dist && sha256sum -c SHA256SUMS.txt)
python3 -B check_package.py
python3 -B package.py ../rc43.1-replay
```

The builder verifies the source digest and both HTML digests. A complete matching dist directory stays untouched. For a clean rebuild, use a fresh working copy that excludes dist entirely. An empty, linked, partial or conflicting directory is refused. Preserve the original copy. Packaging reads the completed run and checks the exact input inventory, receipts, output hashes and release lock. The compatibility entry point `tools/package_deployment.py` goes through the same checks. Both ZIPs use sorted names and fixed timestamps. Use the same Python and zlib versions for byte-for-byte ZIP reproduction. Existing different archives are protected from replacement. A new run creates different receipts and requires its own release review. Never copy results between runs.

The source manifest covers every other file in the source ZIP. The distribution manifest covers both HTML files and release.json. Source and receipt hashes establish consistency. Authenticate a release separately using a trusted signing key.

## Where to look

- [QUALIFICATION.md](QUALIFICATION.md) records the run, limits, environment and reproduction procedure. [verification-summary.json](verification-summary.json) summarizes the included receipts.
- [FIRMWARE.md](FIRMWARE.md) describes the eight profiles, software comparisons and physical test worksheet. All physical cases remain untested.
- [DEPLOYMENT.md](DEPLOYMENT.md) is the private staging guide. [PUBLISHING.md](PUBLISHING.md) lists the outstanding release work.
- `src/` contains the two templates, shared logo, styles and ordered scripts. `dist/` contains the exact browser files. `tests/` includes the checks, fixed expected inventory and upstream pins. `tools/` contains independent download, output, vendor and evidence checks.
- No transaction data, test wallets, screenshots or raw browser logs are needed to reproduce the archives. Public known-answer examples are part of the application.

The application includes the MIT license in [LICENSE.txt](LICENSE.txt). Preserve embedded third-party notices. Complete the dependency and license review before publication.
