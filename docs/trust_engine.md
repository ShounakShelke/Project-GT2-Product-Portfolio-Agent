# Trust Engine

DRAF trustability explains why an answer should or should not be trusted.

Implementation:

```text
backend/app/services/trust_engine.py
```

## Inputs

- accepted evidence count
- official source count
- verified facts
- partial facts
- rejected/missing facts
- configured OEM coverage
- conflict count
- cross-verification status

## Trust Bands

| Score | Status | Meaning |
|---|---|---|
| `71-100` | `TRUSTED` | Strong official evidence and usable extracted facts. |
| `50-70` | `SOMEHOW_TRUSTED` | Partial evidence, missing requested OEM coverage, or limited verification. |
| `0-49` | `NOT_TRUSTED` | Insufficient evidence or out-of-scope/missing source support. |

## OEM Coverage Penalty

When a user requests multiple OEMs and any requested configured OEM has no usable evidence, DRAF:

- marks cross-verification as `Partial`
- caps trust at `70`
- increases missing information by the number of uncovered OEMs
- recommends only among verified evidence

This prevents silent 3-OEM answers when the user asked for 5 or 34 OEMs.

## Current Status

- Volvo, Scania, and Tata seed product queries generally return `TRUSTED`.
- Ashok Leyland portfolio analysis now returns `TRUSTED` when official evidence bootstrap sources produce product-family records.
- Mixed procurement queries involving Ashok Leyland and Daimler India now include those OEMs in coverage and evidence evaluation instead of treating them as absent.

## Frontend Display

The UI shows a compact badge:

```text
[ TRUSTED ] 95%
[ SOMEHOW TRUSTED ] 70%
[ NOT TRUSTED ] 42%
```

Expanded details show evidence count, official sources, cross-verification, missing information, conflicts, and status.
