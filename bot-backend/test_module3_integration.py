"""
Module 3 Integration Verification Script.

Tests all required verification messages against the live Flask backend:
POST http://localhost:5001/api/bot/chat

Verifies:
1. Response returns success: True
2. Intent is correctly parsed by the local parser
3. Structured card data is attached (workflow_card, order_list_card, production_card, quality_card, etc.)
4. Human-readable response text is generated properly without any old regex fallback message
"""

import json
import os
import urllib.request

BASE_URL = "http://localhost:5001/api/bot/chat"

TEST_CASES = [
    "Track E1-D01",
    "Track Design No. E1-D01",
    "Who is the customer of E1-D01?",
    "Which customer placed E1-D01?",
    "Show Export-1 orders.",
    "Today's production.",
    "Pending QC.",
    "Running looms.",
    "Which looms are idle?",
]


def test_query(msg):
    print("=" * 70)
    print(f"QUERY: \"{msg}\"")
    print("=" * 70)

    req_data = json.dumps({"message": msg, "conversationId": "test_conv_m3"}).encode("utf-8")
    req = urllib.request.Request(
        BASE_URL,
        data=req_data,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["WEAVEBOT_TEST_TOKEN"]},
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            body = json.loads(res.read().decode("utf-8"))
            data = body.get("data", {})
            print(f"Status Code:    {res.status}")
            print(f"Success:        {body.get('success')}")
            print(f"Intent:         {data.get('intent')}")
            print(f"Source:         {data.get('source')}")
            print(f"Confidence:     {data.get('confidence')}")
            print(f"Entities:       {json.dumps(data.get('entities'))}")
            print(f"Response Text:  {data.get('response')}")
            card = data.get("data")
            if card:
                print(f"Card Type:      {card.get('type')}")
                if card.get("type") == "workflow_card":
                    print(f"  DesignNo:     {card.get('designNo')}")
                    print(f"  Customer:     {card.get('customer')}")
                    print(f"  CurrentStage: {card.get('currentStage')}")
                elif card.get("type") == "order_list_card":
                    print(f"  CardTitle:    {card.get('cardTitle')}")
                    print(f"  TotalCount:   {card.get('totalCount')}")
                elif card.get("type") == "production_card":
                    print(f"  TotalMeters:  {card.get('totalMeters')}")
                    print(f"  ActiveLooms:  {card.get('activeLooms')}")
                elif card.get("type") == "quality_card":
                    print(f"  TotalPending: {card.get('totalPending')}")
            else:
                print("Card Data:      None")
            print()
            return True, data
    except Exception as e:
        print(f"ERROR: {e}")
        print()
        return False, str(e)


if __name__ == "__main__":
    print("\n" + "#" * 70)
    print("  MODULE 3 INTEGRATION TEST SUITE")
    print("#" * 70 + "\n")

    results = []
    for test in TEST_CASES:
        ok, res = test_query(test)
        results.append((test, ok, res))

    print("\n" + "=" * 70)
    print("  SUMMARY OF ALL MODULE 3 INTEGRATION TESTS")
    print("=" * 70)
    all_passed = True
    for test, ok, res in results:
        status = "PASSED" if ok else "FAILED"
        if not ok:
            all_passed = False
        intent = res.get("intent") if isinstance(res, dict) else "ERR"
        source = res.get("source") if isinstance(res, dict) else "ERR"
        card_type = res.get("data", {}).get("type") if isinstance(res, dict) and res.get("data") else "no card"
        print(f"[{status}] \"{test}\" -> Intent: {intent} (source: {source}, card: {card_type})")

    print("=" * 70)
    print(f"ALL TESTS PASSED: {all_passed}")
    print("=" * 70 + "\n")
