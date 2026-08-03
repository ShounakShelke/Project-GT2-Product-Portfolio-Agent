# audit_runner.py

**Path:** `apps\backend\audit_runner.py`

## Imports
- `asyncio`
- `sys`
- `os`
- `tests.test_universal_recovery_report`
- `traceback`

## Classes

## Functions

## Source Code
```python
#!/usr/bin/env python3
"""
Standalone Universal Recovery Audit Report Generator.

Executes the DRAF pipeline against 5 unmapped OEM test targets and generates
a comprehensive markdown verification report ensuring 100% field completion.

Usage:
    python backend/audit_runner.py

Output:
    backend/logs/universal_recovery_audit_report.md
"""

import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tests.test_universal_recovery_report import UniversalRecoveryAuditor, TEST_COMPANIES


async def main():
    """Run the universal recovery audit."""
    print("\n" + "=" * 80)
    print("DRAF UNIVERSAL RECOVERY AUDIT SUITE - PHASE 10.2")
    print("=" * 80)
    print(f"\nAuditing {len(TEST_COMPANIES)} test companies for 100% field completion...")
    print("\nTest targets:")
    for company in TEST_COMPANIES:
        print(f"  • {company['name']} ({company['expected_category']})")
    print("\n" + "-" * 80 + "\n")

    auditor = UniversalRecoveryAuditor()

    try:
        await auditor.execute_full_audit()
        print("\n" + "=" * 80)
        print(
            "✅ AUDIT COMPLETE - Report saved to: backend/logs/universal_recovery_audit_report.md"
        )
        print("=" * 80 + "\n")
        return 0
    except Exception as exc:
        print(f"\n❌ AUDIT FAILED: {exc}\n")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

```
