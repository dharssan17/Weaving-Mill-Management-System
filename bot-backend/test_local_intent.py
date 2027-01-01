"""Offline integration checks for local intent routing, without mill data."""
import unittest
from unittest.mock import patch

from services.intent_service import detect_local


class LocalIntentTests(unittest.TestCase):
    def test_commands_and_context_skip_model(self):
        with patch("services.semantic_intent.match") as model:
            self.assertEqual(detect_local("List all orders")["intent"], "LIST_ALL_ORDERS")
            result = detect_local("Who is the customer?", {"lastDesignNo": "D1001"})
            self.assertEqual(result["entities"], {"designNo": "D1001"})
            model.assert_not_called()

    def test_semantic_queries_and_identifiers(self):
        for text, expected, entities in [
            ("What was the mill output today?", "TODAYS_PRODUCTION", {}),
            ("Who is D1001 for?", "GET_CUSTOMER", {"designNo": "D1001"}),
            ("Find bill no. 309", "SEARCH_INVOICE", {"invoiceNo": "INV309"}),
            ("Locate delivery note 405", "SEARCH_CHALLAN", {"challanNo": "DC405"}),
        ]:
            with self.subTest(text=text):
                result = detect_local(text)
                self.assertEqual(result["source"], "semantic")
                self.assertEqual(result["intent"], expected)
                self.assertEqual(result["entities"], entities)

    def test_clarification(self):
        for text in ["How is the weather?", "What is the price of yarn?", "Delete invoice INV101"]:
            with self.subTest(text=text):
                self.assertEqual(detect_local(text)["intent"], "UNKNOWN")
