import uuid
from uuid import UUID
from typing import List


def generate_unexisting_uuid(existing_uuids: List[UUID]) -> UUID:
    while True:
        new_uuid = uuid.uuid4()
        if new_uuid not in existing_uuids:
            return new_uuid
    