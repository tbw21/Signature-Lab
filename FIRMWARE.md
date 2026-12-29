# Firmware coverage • RC43.1 • 27 December 2026

These are exact targets, without a claim that they are the latest releases. Coverage is confined to disposable single-signer Bitcoin mainnet BIP84 native SegWit P2WPKH requests without a passphrase. No device was connected. Software tests used public upstream code with test adapters. Physical display, camera, firmware image, secure storage, buttons and operator actions remain unverified.

| Target and upstream source | In-app assistance | Evidence on this HTML |
| --- | --- | --- |
| [SeedSigner 0.8.8](https://github.com/SeedSigner/seedsigner/releases/tag/0.8.8) | Selected fee, full spend and distant address warnings | 9 focused parser comparisons and 24 software returns. 175 matching input signatures. All file changes met existing expectations. |
| [Krux 26.11.0](https://github.com/selfcustody/krux/releases/tag/v26.11.0) | Selected fee, multiple input and distant address warnings | 6 software returns. 8 matching input signatures. All 6 files need review. |
| [Specter DIY 1.10.5](https://github.com/cryptoadvance/specter-diy/releases/tag/v1.10.5) | Manual ownership and change review | 6 software returns. 8 matching input signatures. All 6 files need review. |
| [COLDCARD Q 1.5.3Q](https://github.com/Coldcard/firmware/tree/4e5ba883e0bf8756036f8a84fdbc4b067aa7ad05) | Manual payment, change and locktime review | Shared reader only. Six requests total across this and the Mk row. Q BBQr reassembly tested in software. |
| [COLDCARD Mk4 and Mk5 5.6.3](https://github.com/Coldcard/firmware/tree/3e32e32a49c551b35e7bb3cecbf910241f553537) | Separate manual model choices | Same shared reader. No signing, device validation or Mk camera claim. |
| [Passport Core 2.4.0](https://github.com/Foundation-Devices/passport2/releases/tag/v2.4.0) | Manual fee and locktime review | Checklist only |
| [Jade 1.0.42](https://github.com/Blockstream/Jade/blob/master/CHANGELOG.md) | Manual input amounts and fee review | Checklist only |

The software runs compared 36 returned transactions and 191 signatures. Krux and Specter removed input and applicable output BIP32 derivations from the returned PSBTs. Krux also added a global type 6 field with value zero on the three v2 files. The separate RC43.1 software replay found 16 omitted input paths, 12 omitted output paths and those 3 added flags. The transaction inputs, outputs, amounts, fees, sequences, version and locktime matched. The inspection panel, history and saved details retained the review outcome. They do not by themselves establish wrongdoing or a changed payment. Keep the 12 file review results visible pending independent comparison with real returns. No vendor-specific exemption was added.

## What to check

For account zero, the ordinary cases include payment with change, self-transfer and multiple inputs. Four fee cases use a 10,000 sat payment with 1,000, 2,499, 2,500 or 2,501 sats in fees. Four distance cases use an input at index 17 and a change address at index 1,017, 1,018, 10,017 or 10,018. These cases isolate selected rules. They do not cover every combination of firmware features.

- SeedSigner predicts a high fee above 25% of payment plus self-transfer, excluding internal change. Full spend requires no own output. The distance rule is strictly above the lowest input index plus 10,000.
- Krux uses the software's integer rounding for the 10% warning, a distance strictly above the lowest input index plus 1,000 and the multiple witness-input prompt. See `src/js/20-reference-and-profiles.src.js`. Only the cases in the receipts were compared to upstream code.
- Other exact profiles provide manual checks. A different version or account path gets no warning prediction. The absence of a predicted warning cannot establish approval. Neither a version string nor a recorded observation authenticates the device.

SeedSigner multisig policies, OP_RETURN and unrelated release features remain outside this single-signer comparison. Multisig would need a separate wallet policy, cosigner and partial-signature model. Taproot/Schnorr would need independently verified fixtures and a separate verifier. An interactive protocol such as [BitBox02 anti-klepto](https://bitbox.swiss/bitbox02/threat-model/) requires a compatible host session. A returned file alone cannot demonstrate that exchange. None of these modes is enabled.

## Physical acceptance worksheet

Use one row in [device-record.csv](tests/device-record.csv) for each device, version, request and transport. All physical rows start untested. Use a dedicated test device or an independently confirmed temporary mode. Stop if that could change an existing wallet. Never reset a working device. Do not retain photographs of words, private keys or wallet backups.

1. Independently confirm the firmware release and exact device build. Record model, version, hardware revision, test HTML hash, browser, OS and transport. Use an isolated machine and synthetic requests only. Disconnect after obtaining the files.
2. Select **Test my signer**. Open **Settings → Advanced testing → Device & firmware** to choose a supported case. Load only the generated temporary wallet. Compare its fingerprint and account details. Stop if any detail differs. Use the supported file or QR format for that model.
3. Compare every destination and amount, fee, change, self-transfer, inputs and any warnings against the prepared request. Include PSBT v0 and v2 where supported. Test the applicable fee and distance boundaries. Record an unsupported path as unsupported.
4. Only choose **Yes, everything matches** after actual comparison. Record a refusal, mismatch, uncertainty or transfer failure separately and stop that path. Never dismiss a warning simply to get a completed result. Include a cancellation and retry of the same request.
5. For a response, record the request digest, actual return route, signature result and file review separately. Preserve the original test response privately for independent replay if needed. Keep unresolved differences open. A summary alone cannot reproduce a response.
6. Confirm the temporary state has ended using the manufacturer's procedure. Review each row independently before claiming a given model, firmware or transport works. Recheck changed versions and paths. Never publish private test records.

The exact 16 input hashes and download URLs are in [device-sources.json](tests/device-sources.json). Software results are in the four device receipts under `qualification/`. Input counts vary with generated test transactions.

See [QUALIFICATION.md](QUALIFICATION.md) for precise software coverage and reproducibility.
