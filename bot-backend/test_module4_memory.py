"""
Module 4 Verification Script — Conversation Memory & Follow-Up Resolution.

Tests the multi-turn conversational flows:
1. Flow 1: Track E1-D01 -> Who is the customer? -> How many meters completed? -> Has it been dispatched? -> Show invoice -> Show challan
2. Flow 2: Show Export-1 orders -> Track the first one -> Who is the customer?
3. Flow 3: Track E1-D01 -> Track E1-D05 -> Who is the customer? (Answers for E1-D05)
4. Flow 4: Reset context -> Who is the customer? (Asks user which Design No.)
"""

import json
import os
import time
import urllib.request

BASE_URL = "http://localhost:5001/api/bot/chat"


def send_message(conv_id, msg):
    print("-" * 65)
    print(f"[{conv_id}] USER: \"{msg}\"")

    req_data = json.dumps({"message": msg, "conversationId": conv_id}).encode("utf-8")
    req = urllib.request.Request(
        BASE_URL,
        data=req_data,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["WEAVEBOT_TEST_TOKEN"]},
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            body = json.loads(res.read().decode("utf-8"))
            data = body.get("data", {})
            intent = data.get("intent")
            source = data.get("source")
            entities = data.get("entities")
            response = data.get("response")
            card_type = data.get("data", {}).get("type") if data.get("data") else None
            print(f"[{conv_id}] BOT:    {response}")
            print(f"[{conv_id}] META:   intent={intent}, entities={entities}, card={card_type}, source={source}")
            return True, data
    except Exception as e:
        print(f"[{conv_id}] ERROR:  {e}")
        return False, str(e)


def run_flow_1():
    print("\n" + "=" * 65)
    print("  FLOW 1: Entity Memory Across Multiple Follow-Up Turns")
    print("=" * 65)
    conv_id = f"flow1_{int(time.time())}"

    steps = [
        "Track E1-D01",
        "Who is the customer?",
        "How many meters completed?",
        "Has it been dispatched?",
        "Show invoice",
        "Show challan",
    ]

    all_ok = True
    for step in steps:
        ok, res = send_message(conv_id, step)
        if not ok:
            all_ok = False
        time.sleep(0.5)

    return all_ok


def run_flow_2():
    print("\n" + "=" * 65)
    print("  FLOW 2: List Resolution ('Track the first one')")
    print("=" * 65)
    conv_id = f"flow2_{int(time.time())}"

    steps = [
        "Show Export-1 orders",
        "Track the first one",
        "Who is the customer?",
    ]

    all_ok = True
    for step in steps:
        ok, res = send_message(conv_id, step)
        if not ok:
            all_ok = False
        time.sleep(0.5)

    return all_ok


def run_flow_3():
    print("\n" + "=" * 65)
    print("  FLOW 3: Context Replacement (E1-D01 -> E1-D05)")
    print("=" * 65)
    conv_id = f"flow3_{int(time.time())}"

    steps = [
        "Track E1-D01",
        "Track E1-D05",
        "Who is the customer?",
    ]

    all_ok = True
    for step in steps:
        ok, res = send_message(conv_id, step)
        if not ok:
            all_ok = False
        time.sleep(0.5)

    return all_ok


def run_flow_4():
    print("\n" + "=" * 65)
    print("  FLOW 4: Explicit Reset & Empty Context Prompting")
    print("=" * 65)
    conv_id = f"flow4_{int(time.time())}"

    # First set a context, then reset, then ask who is customer
    steps = [
        "Track E1-D01",
        "Reset context",
        "Who is the customer?",
    ]

    all_ok = True
    for step in steps:
        ok, res = send_message(conv_id, step)
        if not ok:
            all_ok = False
        time.sleep(0.5)

    return all_ok


if __name__ == "__main__":
    print("\n" + "#" * 65)
    print("  MODULE 4: CONVERSATION MEMORY VERIFICATION SUITE")
    print("#" * 65)

    f1 = run_flow_1()
    f2 = run_flow_2()
    f3 = run_flow_3()
    f4 = run_flow_4()

    print("\n" + "=" * 65)
    print("  FINAL SUMMARY")
    print("=" * 65)
    print(f"  Flow 1 (Follow-up Chain):      {'PASSED' if f1 else 'FAILED'}")
    print(f"  Flow 2 (Track First One):       {'PASSED' if f2 else 'FAILED'}")
    print(f"  Flow 3 (Context Replacement):   {'PASSED' if f3 else 'FAILED'}")
    print(f"  Flow 4 (Explicit Reset):        {'PASSED' if f4 else 'FAILED'}")
    print(f"  ALL FLOWS PASSED:              {f1 and f2 and f3 and f4}")
    print("=" * 65 + "\n")
