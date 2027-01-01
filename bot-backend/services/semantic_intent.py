"""Offline semantic matching for questions outside the deterministic command grammar."""
import os
import re
from pathlib import Path
from threading import Lock

MODEL_DIR = Path(__file__).resolve().parents[1] / "models" / "minilm"
EXAMPLES = {
    "LIST_ALL_ORDERS": ["Display the full order book", "Give me a list of every order", "What orders do we have?", "Let me see all orders"],
    "TRACK_ORDER": ["How is this order progressing?", "Check the stage of design", "Where is my order now?", "How far along is the order?"],
    "GET_CUSTOMER": ["Who ordered this design?", "Which client bought this?", "Tell me the buyer's name", "Who placed the order?"],
    "CUSTOMER_ORDERS": ["What orders did the customer place?", "Show this customer's orders", "What did this buyer order?"],
    "TODAYS_PRODUCTION": ["How many metres did we weave today?", "Show today's mill output", "How much cloth was produced today?", "Total fabric woven today", "How many metres did our looms produce today?"],
    "PENDING_QC": ["What is awaiting inspection?", "Orders pending quality checks", "Show the QC queue"],
    "PACKING_STATUS": ["Which orders are being packed?", "Fabric ready to pack", "Packing progress", "How much has been packed?"],
    "DISPATCH_STATUS": ["What orders have been shipped?", "Show outgoing deliveries", "What has gone out for delivery?", "Dispatch report"],
    "RUNNING_LOOMS": ["Which looms are working?", "List the machines currently running", "Machines weaving fabric now"],
    "IDLE_LOOMS": ["Which looms are available?", "List unused machines", "What looms are stopped?", "Show free looms"],
    "SEARCH_INVOICE": ["Find my bill", "Look up the sales invoice", "Show bill number"],
    "SEARCH_CHALLAN": ["Find delivery note", "Retrieve the delivery challan", "Show dispatch slip"],
    "SEARCH_YARN_RETURN": ["Find returned yarn", "Show yarn return receipt"],
    "SEARCH_PURCHASE_ORDER": ["Retrieve purchasing order", "Look up purchase order number"],
    "WORKFLOW_HELP": ["Explain the weaving process", "How does the production workflow work?"],
    "HELP": ["What questions can I ask?", "Show available commands"],
}


class Matcher:
    def __init__(self):
        os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        self.np = np
        self.tokenizer = Tokenizer.from_file(str(MODEL_DIR / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=96)
        self.tokenizer.enable_padding()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(MODEL_DIR / "model_quint8_avx2.onnx"),
                                            options, providers=["CPUExecutionProvider"])
        examples = [phrase for phrases in EXAMPLES.values() for phrase in phrases]
        self.labels = [intent for intent, phrases in EXAMPLES.items() for _ in phrases]
        self.vectors = self.encode(examples)

    def encode(self, texts):
        np = self.np
        tokens = self.tokenizer.encode_batch(texts)
        mask = np.asarray([t.attention_mask for t in tokens], dtype=np.int64)
        inputs = {
            "input_ids": np.asarray([t.ids for t in tokens], dtype=np.int64),
            "attention_mask": mask,
            "token_type_ids": np.zeros_like(mask),
        }
        hidden = self.session.run(None, inputs)[0]
        # Normalization cancels the divisor in masked mean pooling.
        pooled = (hidden * mask[:, :, None].astype(np.float32)).sum(axis=1)
        return pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-9)

    def rank(self, message):
        text = re.sub(r"\b(?:[a-z]{1,4}-?)?\d+(?:-?[a-z]\d+)?\b", "", message, flags=re.I)
        scores = self.vectors @ self.encode([text])[0]
        best = {}
        for label, score in zip(self.labels, scores):
            best[label] = max(best.get(label, -1), float(score))
        return sorted(best.items(), key=lambda pair: pair[1], reverse=True)


_matcher = None
_lock = Lock()


def match(message):
    global _matcher
    with _lock:
        if _matcher is None:
            _matcher = Matcher()
    (label, score), (_, runner_up) = _matcher.rank(message)[:2]
    # Cosine similarity is a ranking score, not a probability.
    if score < 0.55 or score - runner_up < 0.055:
        return "UNKNOWN", score
    return label, score


if __name__ == "__main__":
    if match("Show today's mill output")[0] != "TODAYS_PRODUCTION":
        raise SystemExit("WeaveBot model check failed. Extract the full installation ZIP again.")
    print("WeaveBot offline model ready.")
