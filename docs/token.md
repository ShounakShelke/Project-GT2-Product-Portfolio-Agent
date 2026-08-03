# Token Tracking Module

The token tracking module provides a centralized way to track and manage LLM token usage across all agents in the GT2 system.

## Components

1. **`token_schema.py`**: Defines the Pydantic models for `TokenUsage` and `TokenEvent`.
2. **`token_budget.py`**: Manages budgets per user/session with configurable warning and hard limit thresholds.
3. **`token_tracker.py`**: The core tracking service that records events and enforces budgets.

## Features

- **Granular Tracking**: Tracks input, output, and total tokens per API call.
- **Rich Metadata**: Records model name, agent name, user ID, session ID, and cost.
- **Budget Enforcement**:
  - Soft limits (warning)
  - Hard limits (auto-refusal)
- **Export**: Dashboard-ready JSON export format.
