# Answer Generation Engine

The Answer Generation engine uses a robust Strategy Pattern to automatically detect query intent and format the output appropriately.

## Workflow

1. **Intent Detection (`AnswerFormatter.detect_strategy`):**
   - Matches keywords to determine if the query is a Comparison, Portfolio, Product, Technical, Simple, or Research query.
2. **Strategy Execution:**
   - Routes data to `ComparisonStrategy`, `PortfolioStrategy`, etc.
   - Loads the appropriate markdown template (e.g. `Prompts/templates/comparison.md`).
3. **Mode Application (`ResponseBuilder.build`):**
   - Applies the configured `PortfolioMode` (`V1`, `V1_MAX`, `V2`, `V2_MAX`).
   - Adapts token limits, reasoning depth, and table/chart inclusion based on the mode.
