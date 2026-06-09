from app.schemas.enums import QueryType
from app.schemas.research import QueryPlan


class PlannerAgent:
    def plan(self, plan: QueryPlan) -> QueryPlan:
        steps = [
            "Analyzing Query",
            "Planning Research Strategy",
            "Searching Official Sources",
            "Discovering Product Pages",
            "Reading Webpages",
            "Reading Brochures/PDFs",
            "Extracting Facts",
            "Cross-validating Evidence",
            "Updating Knowledge Graph",
            "Assembling Hybrid Retrieval Context",
            "Generating Answer",
            "Preparing Source Summary",
            "Research Complete",
        ]
        if "portfolio_analysis" in plan.filters:
            steps.insert(10, "Portfolio Agent")
        if "fleet_planning" in plan.filters:
            steps.insert(10, "Fleet Planning Agent")
        if "procurement_analysis" in plan.filters:
            steps.insert(10, "Procurement Agent")
        if "strategy_analysis" in plan.filters or "market_analysis" in plan.filters:
            steps.insert(10, "Strategy Agent")
        plan.workflow_steps = steps
        return plan
