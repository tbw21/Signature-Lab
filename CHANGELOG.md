# Changelog

## 0.20.17-rc43.1 • 27 December 2026 • unsigned candidate

- Remove the old uppercase build label. Retain the candidate version, self-check gate, all warnings and the numbered run indicator. Update the landing-page example and internal error identifier.
- Update build assertions, links and checksums for the new bytes. Earlier qualification records apply only to their original versions.

## 0.20.17-rc43 • 23 December 2026 • unsigned candidate

- Clarify orange results and the scope of a match. Align file inspection and export guidance across Help, results, session summaries and change details.
- Require the expected output identity, verify the staged distribution, preserve identical existing outputs and refuse conflicts. Check test prerequisites before the campaign.
- Include current regression evidence, RC42 comparison and reference notices for inherited dependencies. Keep Krux and Specter metadata reviews visible.

## 0.20.16-rc42 • 23 December 2026 • unsigned candidate

- Center the request QR through the 850/851 px transition. Preserve the request and its existing encoding.
- Start every prepared firmware case at Send. Expand the destination list on Compare and keep confirmation unavailable while it is closed. Retain the controls for stopping or reporting a difference.
- Fit the public header at 320 px. Align the recorded-example links and add a download, checksums and a link to the project repository.
- Restore independent replay, download, vendor and software device checks. Require the exact test inventory and hashes from one completed run. Keep temporary wallets, screenshots and logs out of the archives.
- Correct the large-text test and verify the actual computed size. Repair the checksum list and verify the distribution on clean extraction.

Earlier entries below describe prior versions. Use QUALIFICATION.md for RC42 results.

## 0.20.15-rc41 — Coherent public and application experience

- Added a public `index.html` awareness page using the approved editorial visual direction and a device-neutral illustration, rather than stock or fabricated hardware photographs.
- Added a real `#test-wallet` deep link that opens wallet setup without a duplicate introduction.
- Added a real `#recorded-example` deep link that opens the existing engine-backed Dark Skippy demonstration without modifying session results.
- Closed the example dialog on later workflow/help navigation while preserving its demonstration analysis.
- Applied the awareness page’s shared palette, typography, spacing, hierarchy, and restrained cards to app setup, signing stages, results, Help, Advanced, session views, and dialogs.
- Corrected inherited flex behavior that stretched save actions across wide Results screens; desktop actions are now content-sized and centered while mobile actions are deliberately stacked.
- Preserved RC40’s verification, signing policy, transaction binding, public-export allowlist, evidence retention, native file flow, camera lifecycle, guided plans, and advanced editors.
- Extended deterministic build output and checksums to both the awareness page and application HTML.
- Added **38 public/presentation checks**, including verification of the byte-identical shared wheel asset, deep links, real examples, responsive layouts, accessibility, network boundaries, and the ultrawide/mobile action groups.
- Added **16 stress checks** for 24-word wallets, 20 inputs/outputs, wide layouts, intended 200%/400% text scaling (corrected in RC42), forced colors, and a complete 20-input signature match.
- Retained all **139 core browser checks** and **19 protocol outcomes**, now **193 browser-facing assertions overall**.
- Unified the actual app wheel logo, app favicon, and public-intro logo into `src/assets/brand-logo.b64`; the public intro no longer uses a different drawn symbol. `tools/sync_logo.py` documents the one-time migration to a single shared asset.

## 0.20.14-rc40 — Novice-first guided experience

- Reorganized ordinary signing into **Send → Compare → Return**, with one clear primary action per stage.
- Replaced the mandatory confirmation dropdown with **Yes, everything matches**, a distinct difference action, and safe refusal/uncertainty options.
- Simplified the landing page, result hierarchy, save/replacement dialogs, Session area, and ordinary terminology while retaining precise technical details in Advanced/Help.
- Prioritized a large request QR, recipients, fee, returned amount, and destinations above input counts, raw paths, protocol settings, and technical metadata.
- Added accessible stage indicators, light/dark presentation, responsive transfer/comparison layouts, and clear return/back navigation.
- Prevented inherited `!important` component styles from overriding stage visibility.
- Explicitly releases an active camera when the user backtracks out of response intake; it cannot merely be hidden by the new navigation.
- Kept output/fee review, source/evidence semantics, immutable result snapshots, native file import, session history, and cryptographic verification intact.
- Expanded regression coverage to **139 browser assertions**, including light/dark staged accessibility scans, mobile transfer/compare/return layouts, discrepancy stopping, camera interruption, and complete guided-session flow; all **19 protocol outcomes** still pass.

## 0.20.13-rc39 — RC38 audit remediation

### Workflow and validation

- Connected locktime, UTXO, input amount, derivation path, sequence, output amount, and destination validation to real input/blur events.
- Added accessible error IDs, `aria-invalid`, `aria-describedby`, visible field messages, and tests for every field type.
- Required output and fee confirmation before response intake for every device, not only exact device profiles.
- Opened destination review by default and required an explicit confirmation before enabling import/scan/paste.
- On mobile, placed confirmation after the signer QR and added a post-confirmation jump to signed-response intake.
- Protected incomplete/unverified current response data and unexported result evidence from replacement.
- Added Save evidence, Save summary only, Keep current response, and explicit Discard response and continue actions.
- Bound discard intent to wallet, transaction, policy, epoch, result, session, file, and guided-plan state before applying it.

### Evidence and results

- Displayed the actual matched deterministic reference with a device-provenance caveat.
- Added response-source context and plain-language recovery advice while retaining technical errors.
- File names and sizes are available only for local presentation and are not added to result/evidence exports.
- Enabled native outcome filters in session history.
- Added direct, individually verified downloads of retained public result evidence without exposing private journal attachments.
- Preserved the existing public report/evidence allowlist; the local mnemonic is not exported.
- Added readable local timestamps while retaining ISO timestamps in saved records and as a tooltip.

### Accessibility and UI

- Fixed the three measured light-theme contrast failures.
- Moved input/output remove buttons out of nested disclosure summaries into expanded editors.
- Replaced invalid history article roles with native list markup.
- Added a System theme control alongside Light and Dark.
- Defaulted displayed amounts to sats, retaining BTC/Sats toggles.
- Applied system-local monospace to technical data without fetching fonts.
- Added clear visual and screen-reader cues for links that require an external website/network.
- Added responsive session-history controls and result/source presentation.

### Distribution and tests

- Split the application into editable HTML, JavaScript, and CSS source files.
- Added a deterministic, standard-library-only Python build that emits the CSP hash and source/artifact manifests.
- Added build reproducibility, static ID, resource, and external-link checks.
- Added browser regression tests across Chromium and WebKit, accessibility scans, responsive checks, and native downloads.
- Added protocol regressions and deterministic malformed-PSBT mutation smoke tests.

### Unchanged safety boundaries

- Supported BIP84 P2WPKH ECDSA signing policies and deterministic reference generation.
- Known-answer startup self-check and strict transaction/signature binding.
- Bounded file/text/camera intake, camera lifecycle ownership, and metadata assessment.
- Immutable result/evidence snapshots and explicit public-data export allowlist.
- No automatic evidence retention, no network dependency, and no funded-wallet support.

### Still outstanding

Publisher signing, independent dependency/security review, exhaustive fuzzing, real assistive-technology evaluation, and physical signer/browser/camera qualification are not represented as complete. This build remains a release candidate, not a hardware-safety certificate.
