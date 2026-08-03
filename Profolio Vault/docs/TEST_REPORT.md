# TEST_REPORT.md

**Path:** `docs\TEST_REPORT.md`

# Profolio Test Report

## Execution Summary
- **Total Tests Run**: 60
- **Passed**: 46 (76.6%)
- **Failed**: 14 (23.4%)
- **Warnings**: 4

## Analysis of Failures

The test suite for V1 and V2 functionality successfully compiles following the `ExtractedProduct` architectural fix, but several tests are failing due to integration boundaries and environmental misconfigurations:

### 1. Database & Environment Failures
- **Error**: `GraphConfigurationError: Neo4j credentials are not configured`
- **Impacted Tests**: All `test_api.py` End-to-End endpoints.
- **Root Cause**: The test environment is attempting to reach the live Neo4j knowledge graph without the `NEO4J_URI`, `NEO4J_USER`, and `NEO4J_PASSWORD` environment variables injected via `.env`.

### 2. PyTest Asyncio Missing
- **Error**: `async def functions are not natively supported.`
- **Impacted Tests**: `test_dynamic_discovery.py`, `test_tata_motors_bypass`
- **Root Cause**: The testing environment requires `pytest-asyncio` to execute asynchronous FastApi agent logic. Currently, these tests immediately abort.

### 3. Assertion / Logic Mismatches
- **Error**: `AssertionError: assert 'BUS' == 'Bus'` and `assert 'BUS' == 'BUS_ELECTRIC'`
- **Impacted Tests**: `test_portfolio_category_grouping_and_trust_scores`, `test_electric_bus_classification`
- **Root Cause**: The portfolio intelligence module expects strict uppercase/enum category classifications but the test suite is injecting differently cased mock data, causing strict string matching to fail.

## Next Steps for Production Readiness
1. **Provide Environment Variables**: Inject the OpenAI and Neo4j keys to unblock E2E tests.
2. **Install Testing Plugins**: Run `uv add pytest-asyncio` in the backend environment.
3. **Refactor Assertions**: Standardize case handling (`.upper()`) across the `portfolio_intelligence` module to resolve trivial string assertion errors.
