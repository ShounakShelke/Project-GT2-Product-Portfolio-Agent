# oem_test_suite.py

**Path:** `apps\backend\scripts\oem_test_suite.py`

## Imports
- `asyncio`
- `app.services.testing_docx`
- `app.schemas.research`
- `app.core.database`

## Classes

## Functions

## Source Code
```python
import asyncio
from app.services.testing_docx import TestingDocxBuilder
from app.schemas.research import TestingDocxRequest
from app.core.database import SessionLocal


async def run_tests():
    oems = ["Tata Motors", "BharatBenz", "Volvo", "Atul Auto", "Piaggio"]

    print("Starting Comprehensive OEM Test Suite...")

    async with SessionLocal() as session:
        builder = TestingDocxBuilder(session)

        for oem in oems:
            print(f"\n--- Testing {oem} ---")
            request = TestingDocxRequest(
                conversation=[],
                reports=[],
                metadata={
                    "workflow": "automated-testing",
                    "company": oem,
                    "queries": {
                        "comparison": f"Compare {oem} latest models",
                        "reasoning": f"What are the strategic advantages of {oem} powertrain choices?",
                    },
                },
                timestamps={
                    "startedAt": "2026-01-01T00:00:00Z",
                    "completedAt": "2026-01-01T00:05:00Z",
                },
            )

            try:
                path = await builder.generate(request)
                print(f"[{oem}] SUCCESS: Document generated at {path.name}")
            except Exception as e:
                print(f"[{oem}] ERROR: {str(e)}")

    print("\nTest Suite Completed.")


if __name__ == "__main__":
    asyncio.run(run_tests())

```
