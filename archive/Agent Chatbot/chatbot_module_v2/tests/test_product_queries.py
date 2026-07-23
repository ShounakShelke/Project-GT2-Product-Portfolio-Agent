import pytest
from unittest.mock import patch
from pipelines.rag_pipeline import RAGPipeline

def test_product_query_bypasses_llm():
    pipeline = RAGPipeline()
    
    # Mock json_kg_service to return products
    with patch.object(pipeline.json_kg, 'find_products_by_oem', return_value=[
        {"name": "Ace Gold", "category": "SCV"},
        {"name": "Yodha", "category": "Pickup"}
    ]):
        response = pipeline.generate_response("tell me every product of tata motors cv")
        
        assert "TATA MOTORS COMMERCIAL VEHICLES Products" in response
        assert "Ace Gold" in response
        assert "Yodha" in response
    
    # Verify formatter was NOT called for lists (bypass check)
    with patch.object(pipeline.formatter, 'format_report') as mock_formatter:
        pipeline.generate_response("tell me every product of tata motors cv")
        mock_formatter.assert_not_called()

def test_empty_context():
    pipeline = RAGPipeline()
    
    # Mock all to return nothing
    with patch.object(pipeline.query_router, 'route', return_value=({}, False)):
        response = pipeline.generate_response("asdfasdfasdf")
        assert response == "No information found."
