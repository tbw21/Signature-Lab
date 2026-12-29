# RC43.1 verification record

**27 December 2026 · Unsigned candidate · Private use only**

The revision removes uppercase build labels from the app, introduction, source and supporting files. It keeps regular workflow language, temporary-wallet warnings and the unqualified release status. This changes the output hashes. Results below come from a fresh complete 14-stage software run on the corrected files. An initial draft still capitalized two captions through CSS. Its measurements are excluded.

## Frozen identity

| Item | SHA-256 |
| --- | --- |
| Application | `dcde72319de53552ad3122ca7d77c2526a1a8782702bd2738404b1682ba7708e` |
| Introduction | `0d07571d86a75a3e523ad25fa5593d64e6bdf52699148bd3375a1f710aff1722` |
| Source map | `02f2d0cf1e2e15b9d38604109081b6805afc9f6a50ea35d14edd00ee67e476e0` |
| 66 frozen files | `1476bfd93f81e470d03c7a1e3697048131e1f86ed28f970341171340068f0f46` |

Run `a1b43acdf2cb46449d85662f9ea08574` verified the frozen inventory before and after each stage. The completion record binds the freeze and all 14 results. The delivery lock covers that record and post-run documentation. See preservation.json for the exact application source comparison.

## Software results

| Group | Verified scope | Result |
| --- | --- | --- |
| Build and release | 17 build checks including clean rebuilds, conflicts, linked files, interrupted writes and four concurrent writers. Two reproducible HTML outputs, embedded script digest, manifest, links, IDs, shared logo, pako match and output identity | Passed |
| Browser | RC43 suite updated for RC43.1 identity and labels, including 48 startup reference signatures, test wallet, manual and guided workflows, validation, evidence controls, export, file and paste handling, retry and discrepancy paths | 139/139 assertions |
| Presentation | Intro, navigation, example, responsive layout and results grouping | 38/38 |
| Stress | 24 words, 20 inputs and 20 outputs, all 20 signatures, forced colors and actual computed 200% and 400% root font sizes | 16/16 |
| Protocol | Existing v0/v2 PSBT and QR outcomes, including the two original 64-case checks | 19/19 on an instrumented copy |
| Automated accessibility | All expected named reports from the browser, presentation and stress groups | 19/19 present, zero reported violations |
| New requests | All 11 presets before and after setup, new request digest, Send first, unknown firmware, output order and collapsed confirmation | 22/22 preset routes |
| Displayed QR | One fixed disposable request in UR and BBQr at 320, 390, 768, 850, 851, 1024, 1366, 1440, 1920 and 2364 CSS px | 20/20 samples, 50/50 frame observations |
| Downloads | Standalone HTML and checksums from a loopback-only server in Chromium and WebKit | 4/4 matched |
| Independent evidence replay | One downloaded current result and a retained one-entry session | Both consistent |
| Device software | SeedSigner, Krux and Specter, plus a shared COLDCARD reader | 36 returns, 191 matching input signatures, 12 metadata reviews, 6 reader-only cases |

The protocol tests expose internal functions in a temporary instrumented derivative. Its hash appears in protocols.json. It is excluded from distribution. The signed historical RC36 fixture passed the download verifier. Five negative controls were rejected, including use of the old signature with RC43.1. This does not authenticate RC43.1.

## Interaction and limitations

All 12 warm panel changes preserved state. Two-frame latency measured 29.65 ms median and 70.5 ms maximum in this shared environment. RC43 recorded 28.1 ms median and 30.5 ms maximum. These isolated observations include a slower first sample on this run and do not establish performance parity or a user-device limit.

A separate check on the same HTML covered the introduction, wallet, transfer, comparison and result in Chromium, Firefox and WebKit at 320, 390, 768 and 1440 CSS pixels. It checked the rendered wording, version, retained numbering and horizontal overflow. It reported no external requests or page errors. See supplemental.json. Manual review sampled mobile and desktop screenshots, including results, advanced editing, validation and dark appearance. It did not cover every combination of state and screen.

The RC36 historical analysis remains separate in the qualification archive under history/RC43. Its earlier adapted browser and functional counts do not qualify RC43.1. The original historical campaign, device checks, physical scanning, native phones, independent review, owner signing and actual HTTPS hosting remain outside this result. See PUBLISHING.md.

## Reproduce the checks

Use a fresh, isolated Linux test environment without personal data, wallet secrets or credentials. The recorded run used x86-64 Linux, Python 3.12.16 and the versions in `requirements-dev.txt`. It used Playwright Chromium 161.0.8219.4 and WebKit 27.2, GnuPG, libzbar.so.0 and the Playwright browser libraries. The additional browser comparison used Chromium, WebKit and Firefox 162.0.1. The device harnesses use upstream software with test adapters, simulated confirmations and generated test data. Some launch headless Chromium without its sandbox. Run only on a disposable, isolated test host. No upstream executable, device firmware, browser binary or environment is bundled.

1. Check the source ZIP and its manifest first. Make a separate clean working copy with the frozen inputs from `qualification/freeze.json`. Preserve the original receipts outside that copy. The runner refuses prior qualification and test-artifact directories.
2. Install the pinned Python test dependencies and matching Playwright Chromium and WebKit engines. Set CHROMIUM_PATH to the absolute Chromium executable. Prepare the 16 inputs at the exact relative paths in `tests/device-sources.json` under a separate cache. Verify the supplied SHA-256 values before use.
3. Prepare the [RC36 release](https://github.com/tbw21/Signature-Lab/releases/tag/v0.20.12-rc36) HTML, its .html.sig and tbw-release-key.asc in a separate directory. Supply the [pako 1.0.11 archive](https://registry.npmjs.org/pako/-/pako-1.0.11.tgz) separately. Exact fixture names and hashes are enforced in `tests/release_checks.py`.
4. Run the command below from the clean working copy. It requires local browser processes and an ephemeral loopback port. Keep raw logs, screenshots and wallet files private. A failed stage leaves the run unqualified. The shipped packager accepts the reviewed receipts only. A fresh run has a different identity and random case counts can vary.

```sh
python3 -B qualify.py "$DEVICE_CACHE" "$PUBLIC_FIXTURE" "$PAKO_TGZ"
```

The packaging check uses temporary copies and checks refusal of missing, stale, incomplete and inconsistent records. The two delivered archives can be replayed offline from the original source tree as described in README.md.
