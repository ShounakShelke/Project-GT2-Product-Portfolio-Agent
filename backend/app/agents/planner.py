from app.schemas.enums import QueryType
from app.schemas.research import QueryPlan


class PlannerAgent:
    def plan(self, plan: QueryPlan) -> QueryPlan:
        base = ["Query Analysis", "Research Planning", "Source Discovery"]
        if plan.query_type in {QueryType.PRODUCT_DETAIL, QueryType.SPECIFICATION_QUERY}:
            tail = ["Web Reading", "PDF Reading", "Fact Extraction", "Validation", "Knowledge Storage", "Report Generation", "Response Ready"]
        elif plan.query_type == QueryType.PRODUCT_COMPARISON:
            tail = ["Web Reading", "PDF Reading", "Fact Extraction", "Validation", "Knowledge Storage", "Report Generation", "Response Ready"]
        else:
            tail = ["Web Reading", "Fact Extraction", "Validation", "Knowledge Storage", "Report Generation", "Response Ready"]
        plan.workflow_steps = base + tail
        return plan
