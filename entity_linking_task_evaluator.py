import json
from typing import List, Dict, Set, Tuple
from echo_edge_model import Account
from dataclasses import is_dataclass
from entity_linking_task import (
    EntityDetectionTaskBase,
    EntityDetectionTaskDummyExample1,
    EntityDetectionTaskDummyExample2,
    EntityDetectionTaskDummyExample3,
)


# =========================
# DATA LOADING
# =========================

def load_accounts_for_learning(json_path: str) -> List[Account]:
    """
    FIX 1: The original called Account.from_dict() on the top-level
    {"accounts": [...]} dict instead of iterating over the list inside it.
    Now correctly loops over each account dict and builds Account objects.
    """
    with open(json_path) as json_file:
        data = json.load(json_file)
    accounts = []
    for account_dict in data["accounts"]:          # iterate the list
        accounts.append(Account.from_dict(account_dict))
    return accounts


def load_test_for_prediction(json_path: str) -> List[dict]:
    with open(json_path) as json_file:
        data = json.load(json_file)
    return data


# =========================
# LEARNING (recursive index)
# =========================

def learn(
    targets: List[EntityDetectionTaskBase],
    entity,                          # dataclass instance OR plain dict
    seen=None,
    parent_account: str = None,
):
    """
    FIX 2: The original only recursed into attributes that were dataclass
    instances.  But your JSON produces nested plain dicts (billing_address,
    FNOL, claim_case_details, etc.) which are loaded as dicts, not dataclasses.
    This version handles BOTH cases:
      - If `entity` is a dataclass  -> convert to dict via to_dict(), index it,
                                       then recurse into its values.
      - If `entity` is a plain dict -> index it directly, then recurse into
                                       its values.
      - If `entity` is a list       -> recurse into each element.
    The `seen` set (keyed by id()) prevents infinite loops on shared references.
    """
    if seen is None:
        seen = set()

    # --- already visited? ---------------------------------------------------
    obj_id = id(entity)
    if obj_id in seen:
        return
    seen.add(obj_id)

    # --- resolve to a plain dict --------------------------------------------
    if is_dataclass(entity):
        entity_doc = entity.to_dict()
    elif isinstance(entity, dict):
        entity_doc = entity
    else:
        return  # primitive value — nothing to index

    # --- stamp with entity_type and parent account --------------------------
    entity_doc["entity_type"] = (
        entity.__class__.__name__ if is_dataclass(entity) else "dict"
    )
    if parent_account and "SF18_ID" not in entity_doc:
        entity_doc["SF18_ID"] = parent_account

    # --- hand the document to every model ------------------------------------
    for target in targets:
        target.add_learning_document(entity_doc, obj_id)

    # --- recurse into nested values ----------------------------------------
    current_account = entity_doc.get("SF18_ID", parent_account)

    for key, value in entity_doc.items():
        if key == "entity_type":
            continue                 # skip the tag we just added
        if isinstance(value, dict):
            learn(targets, value, seen, current_account)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict) or is_dataclass(item):
                    learn(targets, item, seen, current_account)


# =========================
# EVALUATION MODEL  (replaces the TODO)
# =========================

class EvaluationResult:
    """
    Accumulates per-model stats across all test cases.

    Metrics
    -------
    Accuracy  : fraction of test cases where the TOP prediction exactly
                matches expected_account.  (Original metric, kept for
                backward compatibility.)
    Precision : TP / (TP + FP)
                "Of the accounts we returned, how many were correct?"
    Recall    : TP / (TP + FN)
                "Of the correct accounts, how many did we find?"
    F1        : harmonic mean of Precision and Recall.

    A prediction is considered a HIT if expected_account appears anywhere
    in the returned result list (not just position 0).  This is fairer than
    only checking [0], because some models may rank the correct account
    second or third.
    """

    def __init__(self, model_name: str, total_tests: int):
        self.model_name = model_name
        self.total_tests = total_tests

        # Raw counters
        self.tp = 0   # expected account found in results
        self.fp = 0   # results returned but expected account NOT among them
        self.fn = 0   # expected account not found (result empty or wrong)
        self.top1_hits = 0  # expected account is result[0]  (strict accuracy)

    # --- update ------------------------------------------------------------

    def record(self, predicted_ids: List[str], expected_id: str):
        """
        predicted_ids : list of account_id strings returned by model.predict()
        expected_id   : the ground-truth SF18_ID from the test case
        """
        if expected_id in predicted_ids:
            self.tp += 1
            if predicted_ids[0] == expected_id:
                self.top1_hits += 1
            # Every extra ID beyond the correct one is a false positive
            self.fp += len(predicted_ids) - 1
        else:
            # Model returned something (or nothing) but missed the target
            self.fn += 1
            self.fp += len(predicted_ids)   # everything it returned is wrong

    # --- computed metrics --------------------------------------------------

    @property
    def accuracy(self) -> float:
        """Strict top-1 accuracy (original metric)."""
        return self.top1_hits / self.total_tests if self.total_tests else 0.0

    @property
    def hit_rate(self) -> float:
        """Relaxed: correct account anywhere in the result list."""
        return self.tp / self.total_tests if self.total_tests else 0.0

    @property
    def precision(self) -> float:
        return self.tp / (self.tp + self.fp) if (self.tp + self.fp) else 0.0

    @property
    def recall(self) -> float:
        return self.tp / (self.tp + self.fn) if (self.tp + self.fn) else 0.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return (2 * p * r / (p + r)) if (p + r) else 0.0


# =========================
# MAIN
# =========================

if __name__ == "__main__":

    # --- instantiate models ------------------------------------------------
    targets: List[EntityDetectionTaskBase] = [
        EntityDetectionTaskDummyExample1(),
        EntityDetectionTaskDummyExample2(),
        EntityDetectionTaskDummyExample3(),
    ]

    # --- learn -------------------------------------------------------------
    print("Loading training data …")
    accounts: List[Account] = load_accounts_for_learning("./learning_dataset.json")
    print(f"  Loaded {len(accounts)} accounts")

    print("Teaching models …")
    for account in accounts:
        learn(targets, account)
    print("  Done")

    # --- predict & evaluate ------------------------------------------------
    print("\nLoading test data …")
    test_data = load_test_for_prediction("./test_dataset.json")
    print(f"  Loaded {len(test_data)} test cases")

    # Create one EvaluationResult per model
    results: List[EvaluationResult] = [
        EvaluationResult(t.__class__.__name__, len(test_data)) for t in targets
    ]

    print("Running predictions …")
    for test in test_data:
        sender     = test["sender"]
        recipients = test["recipients"]
        message    = test["message"]
        expected   = test["expected_account"]   # SF18_ID ground truth

        for i, target in enumerate(targets):
            prediction = target.predict(sender, recipients, message)

            # Extract account_id strings from whatever the model returns.
            # Handles objects with attributes OR plain dicts, and checks
            # both "account_id" and "SF18_ID" keys since your data uses SF18_ID.
            predicted_ids: List[str] = []
            for item in prediction:
                if hasattr(item, "account_id"):
                    predicted_ids.append(item.account_id)
                elif isinstance(item, dict) and "account_id" in item:
                    predicted_ids.append(item["account_id"])
                elif hasattr(item, "SF18_ID"):
                    predicted_ids.append(item.SF18_ID)
                elif isinstance(item, dict) and "SF18_ID" in item:
                    predicted_ids.append(item["SF18_ID"])

            results[i].record(predicted_ids, expected)

    # --- print summary -----------------------------------------------------
    print("\n" + "=" * 90)
    print(f"{'Model':<40} {'Acc':>6} {'Hit':>6} {'Prec':>6} {'Rec':>6} {'F1':>6}")
    print("-" * 90)
    for r in sorted(results, key=lambda x: -x.f1):
        print(
            f"{r.model_name:<40} "
            f"{r.accuracy:>5.1%} "
            f"{r.hit_rate:>5.1%} "
            f"{r.precision:>5.3f} "
            f"{r.recall:>5.3f} "
            f"{r.f1:>5.3f}"
        )
    print("-" * 90)

    best = max(results, key=lambda x: x.f1)
    print(f"\n  Best model: {best.model_name}  (F1 = {best.f1:.3f})\n")
