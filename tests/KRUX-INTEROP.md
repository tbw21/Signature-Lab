# Krux 26.11.0 software interoperability

This offline harness exercises six ordinary BIP84 requests using Signature Lab’s disposable wallet. Run it in a disposable Linux test environment with no personal data. It requires Python 3.12, Playwright, Pillow, Chromium and libzbar.so.0. The feasibility run used Python 3.12.16, Playwright 1.62.0, Pillow 13.0.0, Chromium 133.0.6943.0 and embit’s CPython backend. The test process uses an isolated offline browser context. No real device or wallet is needed.

## Pinned upstream inputs

Download these two unmodified public archives to an isolated cache before running. The harness verifies their hashes before extracting Python modules to a fresh temporary directory. It does not retrieve any files during the test.

- [krux.tar.gz](https://codeload.github.com/selfcustody/krux/tar.gz/refs/tags/v26.11.0) is the [v26.11.0 release](https://github.com/selfcustody/krux/releases/tag/v26.11.0) at commit `659df8d38f2a1f92ca1f96180a818659a2e90240`. Its SHA-256 is `f4f684778dc680a4e60ebe167886cf2f5cba170ac82fa38a5514020cfa8810f8`.
- [embit.tar.gz](https://codeload.github.com/diybitcoinhardware/embit/tar.gz/28cc84f0b882bc8ab8b4aabf10725ce1588a6451) is the [vendor/embit submodule](https://github.com/selfcustody/krux/tree/659df8d38f2a1f92ca1f96180a818659a2e90240/vendor) at commit `28cc84f0b882bc8ab8b4aabf10725ce1588a6451`. Its SHA-256 is `f7c5d34fdb94bb304d72ae71112980fa33ba4b1a58f4e09705046e81e82ffaef`.

Pinning the downloaded files establishes reproducibility. Publisher signatures need independent verification.

## Invocation

Use the approved HTML hash from the frozen build record. Pass an absolute path for Chromium. Use a fresh output filename for each new candidate.

```bash
cd ~/Downloads
python3 -B /path/to/krux_roundtrip.py /path/to/test.html EXPECTED_HTML_SHA256 \
  --profile --archives /path/to/cache --chromium /path/to/chromium
```

With `--profile`, the harness selects Krux and 26.11.0 in the app state, compares the expected ordered warnings and simulates a user recording confirmation. It checks that the result’s screen observation records confirmation separately. Use this option for every qualification run.

## Scope and expected outcomes

The harness compares the wallet fingerprint, reads actual Signature Lab BBQr canvas pixels with libzbar, reconstructs the PSBT with Krux, checks exact request bytes and verifies the spend and change text from Krux. It runs the three [Krux review methods](https://github.com/selfcustody/krux/blob/659df8d38f2a1f92ca1f96180a818659a2e90240/src/krux/pages/home_pages/home.py#L418-L470) independently with a text collector. The [Krux signing and trimming code](https://github.com/selfcustody/krux/blob/659df8d38f2a1f92ca1f96180a818659a2e90240/src/krux/psbt.py#L546-L626) then processes each request separately. Signature Lab receives the resulting BBQr frame text. Screen behavior and device buttons remain untested.

Each case spends 10,000 sats and returns 20,000 sats to change. Each runs with PSBT v0 and v2. The lowest input derivation index is 17.

| Inputs | Fee in sats | Change index | Expected warning codes |
|---|---|---|---|
| 1 | 300 | 19 | None |
| 1 | 1,000 | 19 | high_fee |
| 2 | 1,001 | 1,018 | unverified_inputs, distant_address, high_fee |

Require an exit code of zero and the final record with `complete=true`, six matches, six reviews and eight verified input signatures. Each trimmed PSBT omits the input and output derivation fields while retaining witness UTXOs. The v2 response also adds a global transaction modifiability field. The harness requires the separate file-review result for these exact changes. It never dismisses them because a device label was set. Session identifiers, seed words, PSBT payloads, signatures and addresses are omitted from the receipt.

Krux’s Python application and pinned embit process the test data. CPython shims replace board settings, text localization, base32, raw DEFLATE, display and QR rendering. BC-UR is unused. This test cannot establish optical reliability, target hardware execution, firmware image provenance, genuine user review or device security. It does not run the entire firmware or send any transaction to a network.
