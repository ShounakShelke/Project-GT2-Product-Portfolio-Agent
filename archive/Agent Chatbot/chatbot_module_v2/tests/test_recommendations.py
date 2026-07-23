import pytest
from services.recommendation_engine_v2 import RecommendationEngineV2

def test_recommendation_scoring():
    engine = RecommendationEngineV2()
    user_criteria = {'payload': 1500}
    products_data = [
        {'product': 'Truck A', 'payload': 1500, 'price': 800000},
        {'product': 'Truck B', 'payload': 750, 'price': 400000}
    ]
    
    results = engine.recommend(user_criteria, products_data)
    
    assert len(results) == 2
    assert 'recommendation_score' in results[0]
