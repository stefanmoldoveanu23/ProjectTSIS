import pydantic
from google.cloud.firestore_v1 import DocumentSnapshot, DocumentReference
from typing import Self

class BaseModel(pydantic.BaseModel):
    @classmethod
    def from_document(cls, document: DocumentSnapshot | DocumentReference) -> Self:
        if document is DocumentReference:
            document = document.get()

        dictionary = document.to_dict()
        dictionary["id"] = document.id

        return cls.model_validate(dictionary)

    def into_document(self) -> dict:
        dictionary = self.model_dump()
        if "id" in dictionary:
            del dictionary["id"]
        dictionary = { k: v for (k, v) in dictionary.items() if v is not None }

        return dictionary