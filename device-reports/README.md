# Device test reports

Results from physical signers tested with Signature Lab. Each result covers only the listed firmware, transactions and transfer method. It is not firmware certification.

| Device | Firmware | Lab version | Transfer | Transactions matched | Input signatures | Date | Files |
| --- | --- | --- | --- | ---: | ---: | --- | --- |
| COLDCARD Mk5 | 5.6.3 | v0.20.12-rc36 | MicroSD | 20 of 20 | 139 | 2026-12-29 | [Report](coldcard-mk5-5.6.3/COLDCARD-Mk5-5.6.3-Signature-Lab-Report-2026-12-29.pdf), [evidence](coldcard-mk5-5.6.3/MK5-5.6.3-session-evidence-020.json), [record](coldcard-mk5-5.6.3/MK5-5.6.3-session-record-020.json), [replay](coldcard-mk5-5.6.3/MK5-5.6.3-replay-020.json) |

## Notes

- **COLDCARD Mk5 5.6.3:** every completed response matched the Bitcoin Core low-R reference. At test 8 the previous test's file was imported again by mistake. The Lab rejected it and the correct file matched. The firmware version was observed by the operator.

## Check a result yourself

From the source root:

```sh
python3 tools/replay_evidence.py device-reports/coldcard-mk5-5.6.3/MK5-5.6.3-session-evidence-020.json --output replay.json
```
