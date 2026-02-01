from dataclasses import dataclass
from typing import List

from dataclasses_json import dataclass_json


@dataclass_json
@dataclass
class AccountPrediction:
    account_id: str
    confidence: float


class EntityDetectionTaskBase(object):
    def __init__(self):
        super().__init__()

    def add_learning_document(self, doc: dict, doc_id: str) -> None:
        pass

    def predict(self, sender: str, recipients: List[str], test_data: str) -> List[AccountPrediction]:
        pass


class EntityDetectionTaskDummyExample1(EntityDetectionTaskBase):
    def __init__(self):
        super().__init__()

    def add_learning_document(self, doc: dict, doc_id: str) -> None:
        #print(doc)
        pass

    def predict(self, sender: str, recipients: List[str], test_data: str) -> List[AccountPrediction]:
        return []  #  No prediction was found


class EntityDetectionTaskDummyExample2(EntityDetectionTaskBase):
    def __init__(self):
        super().__init__()

    def add_learning_document(self, doc: dict, doc_id: str) -> None:
        #print(doc)
        pass

    def predict(self, sender: str, recipients: List[str], test_data: str) -> List[AccountPrediction]:
        #  Always Identifies the same account
        return [AccountPrediction("e50a20f4-a7ea-4e69-aa22-a7a7b3922bf4", 0.5)]


class EntityDetectionTaskDummyExample3(EntityDetectionTaskBase):
    def __init__(self):
        super().__init__()
        self.map = {}

    def add_learning_document(self, doc: dict, doc_id: str) -> None:
        if doc.get("email"):
            self.map[doc.get("email")] = doc["SF18_ID"]

    def predict(self, sender: str, recipients: List[str], test_data: str) -> List[AccountPrediction]:
        result:  List[AccountPrediction] = []
        if sender in self.map:
            result.append(AccountPrediction(self.map[sender], 1))
        for email in recipients:
            if email in self.map:
                result.append(AccountPrediction(self.map[email], 1))
        return result
