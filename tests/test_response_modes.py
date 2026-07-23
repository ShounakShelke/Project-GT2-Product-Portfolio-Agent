import unittest
from Core.engine.answer_strategy import AnswerStrategy

class TestResponseModes(unittest.TestCase):
    def setUp(self):
        self.strategy = AnswerStrategy()
        
    def test_simple_question(self):
        query = "What is the warranty period for Tata Ace EV?"
        modes = ["Portfolio_V1", "Portfolio_V1_MAX", "Portfolio_V2", "Portfolio_V2_MAX"]
        
        for mode in modes:
            response = self.strategy.generate_response(query, "context", mode)
            self.assertIsNotNone(response)
            if mode == "Portfolio_V1":
                self.assertNotIn("|", response, "V1 should not have tables")
                
    def test_comparison_query(self):
        query = "Compare Tata Ace EV with Mahindra Zeo for last-mile cargo applications in India."
        modes = ["Portfolio_V1", "Portfolio_V1_MAX", "Portfolio_V2", "Portfolio_V2_MAX"]
        
        for mode in modes:
            response = self.strategy.generate_response(query, "context", mode)
            self.assertIsNotNone(response)
            if "V2" in mode:
                self.assertIn("Executive Summary", response, f"{mode} must contain Executive Summary")
                self.assertIn("Recommendation", response, f"{mode} must contain Recommendation")

if __name__ == '__main__':
    unittest.main()
