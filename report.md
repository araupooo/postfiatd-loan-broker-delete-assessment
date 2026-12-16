# Postfiatd LoanBrokerDelete Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit.

## Source inventory
- `src/xrpld/app/tx/detail/LoanBrokerDelete.cpp` L15-L21 preflight: zero LoanBrokerID temINVALID.
- LoanBrokerDelete.cpp L23-L99 preclaim: broker missing tecNO_ENTRY; non-owner tecNO_PERMISSION; broker OwnerCount != 0 (loans outstanding) tecHAS_OBLIGATIONS; vault missing tefBAD_LEDGER; DebtTotal rounding (towards zero at vault scale) non-zero tecHAS_OBLIGATIONS (defensive); cover > 0 and owner deep-frozen blocks.
- LoanBrokerDelete.cpp L101-L195 doApply: remove from owner+vault directories (tefBAD_LEDGER on failure), cover sent pseudo -> owner fee-waived, empty holding removed, pseudo balance/owner-count/directory must be empty else tecHAS_OBLIGATIONS, erase pseudo+broker, owner count -2.

## Findings
- F1 (medium): deletion impossible with outstanding loans (OwnerCount) — broker lifecycle bound to loan cleanup.
- F2 (low): dust DebtTotal rounding to zero at vault scale does not block deletion.
- F3 (low): remaining cover returns to owner on deletion, unless owner deep-frozen.
- F4 (info): fail-closed tefBAD_LEDGER on directory inconsistencies.

## Claim-to-evidence index
- Preflight/preclaim gates: [source-derived] LoanBrokerDelete.cpp#L15-L99; cases zero-broker-id, broker-missing, not-owner, loans-outstanding, debt-remaining, debt-dust-rounds-zero, cover-deep-frozen-owner, cover-zero-frozen-ok, delete-clean.
- Owner count release: [source-derived] LoanBrokerDelete.cpp#L182-L190; case owner-count-release.
- Account deletion interaction: [source-derived] gone broker tecNO_ENTRY; case account-deletion-broker-gone. [unsupported] live deleted-broker state.
- Resource exhaustion: [modelled] fee-bounded delete count; cases resource-exhaustion-1000-deletes, resource-exhaustion-fee-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/brokerdelete.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
