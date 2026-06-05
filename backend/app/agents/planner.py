from app.schemas.enums import QueryType
from app.schemas.research import QueryPlan


class PlannerAgent:
    def plan(self, plan: QueryPlan) -> QueryPlan:
        plan.workflow_steps = [
            "Analyzing Query",
            "Planning Research Strategy",
            "Searching Official Sources",
            "Discovering Product Pages",
            "Reading Webpages",
            "Reading Brochures/PDFs",
            "Extracting Facts",
            "Cross-validating Evidence",
            "Generating Answer",
            "Calculating Trust Score",
            "Research Complete",
        ]
        return plan
