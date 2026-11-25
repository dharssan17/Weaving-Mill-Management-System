"""
Module 2 Test Script — Verify LLM-powered intent detection.

Tests the full pipeline: User message → LLMService → ActionRouter → Response
Falls back to rule-based IntentService if LLM is unavailable.

Run from the bot-backend directory:
    python test_module2.py
"""

import os
import sys
import json

# Load env vars before importing services
from dotenv import load_dotenv
load_dotenv()

from services.llm_service import get_llm_service
from services.intent_service import detect_intent as rule_based_detect
from services.action_router import route as action_route

# ─── Test Cases ──────────────────────────────────────────

TEST_MESSAGES = [
    "Track E1-D01",
    "Track Design No E1-D01",
    "Who is the customer of E1-D01?",
    "List all orders",
    "Show Export-1 orders",
    "Today's production",
    "Pending QC",
    "Search Invoice INV101",
    "Running looms",
    "Which looms are idle?",
    "Help",
    "Hello",
]

def print_divider():
    print("-" * 70)

def test_llm_intent_detection():
    llm = get_llm_service()

    print("\n")
    print("=" * 70)
    print("  MODULE 2 - LLM-Powered Intent Detection Test")
    print("=" * 70)
    print(f"  LLM Configured: {llm.is_configured}")
    print(f"  Model: {llm._model}")
    print("=" * 70)

    results = []

    for msg in TEST_MESSAGES:
        print_divider()
        print(f"  USER: \"{msg}\"")
        print_divider()

        # LLM detection (with automatic fallback)
        intent_result = llm.detect_intent(msg)

        print(f"  Source:     {intent_result.get('source', 'unknown')}")
        print(f"  Intent:     {intent_result.get('intent')}")
        print(f"  Entities:   {json.dumps(intent_result.get('entities', {}))}")
        print(f"  Confidence: {intent_result.get('confidence')}")

        # Route through ActionRouter
        service_result = action_route(intent_result)
        data = service_result.get("data", {}) if service_result else {}
        data_type = data.get("type", "N/A") if isinstance(data, dict) else "N/A"
        print(f"  Data Type:  {data_type}")

        results.append({
            "message": msg,
            "intent": intent_result.get("intent"),
            "entities": intent_result.get("entities"),
            "confidence": intent_result.get("confidence"),
            "source": intent_result.get("source"),
            "data_type": data_type,
        })

        print()

    # Summary
    print("=" * 70)
    print("  SUMMARY")
    print("=" * 70)
    llm_count = sum(1 for r in results if r["source"] == "llm")
    fallback_count = sum(1 for r in results if r["source"] == "fallback")
    print(f"  Total tests:    {len(results)}")
    print(f"  LLM-resolved:   {llm_count}")
    print(f"  Fallback-used:  {fallback_count}")
    print("=" * 70)


def test_rule_based_fallback():
    """Test the rule-based fallback independently."""
    print("\n")
    print("=" * 70)
    print("  RULE-BASED FALLBACK TEST")
    print("=" * 70)

    for msg in TEST_MESSAGES:
        result = rule_based_detect(msg)
        print(f"  \"{msg}\"")
        print(f"    -> Intent: {result['intent']}, Entities: {json.dumps(result['entities'])}, Conf: {result['confidence']}")
        print()


if __name__ == "__main__":
    print("\n[1/2] Testing rule-based fallback...")
    test_rule_based_fallback()

    print("\n[2/2] Testing LLM-powered intent detection...")
    test_llm_intent_detection()
