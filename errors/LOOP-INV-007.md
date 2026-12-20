# LOOP-INV-007 — Authority Boundary Preservation Violated

- **Code**: `LOOP-INV-007`
- **Severity**: error
- **Trigger**: Manifest permits self-merge, omits independent Validator App approval, or bypasses human gates.

## Remediation

1. Set `forbidSelfMerge: true`, `requireIndependentValidator: true`, and `preserveHumanGates: true` in `authorityBoundary`.
2. Keep operational orchestration (`cotutorial`) strictly separate from merge/review authority (`wellmanifest/autonomy`, `wellmanifest/merge`).
3. Re-run `python3 standard/conformance.py`.
