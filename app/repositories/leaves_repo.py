from typing import Any, Optional, Iterable
from datetime import datetime
from app.data.db import get_leaves_col
from app.data.models import LeaveCreate, to_public
from uuid import uuid4

class LeavesRepo:
    def __init__(self):
        self.col = get_leaves_col()

    async def create(self, payload: LeaveCreate) -> dict:
        now = datetime.utcnow()
        doc = {
            "_id": str(uuid4()),
            "employeeId": payload.employeeId,
            "type": payload.type,
            "status": "PENDING",
            "reason": payload.reason,
            "startDate": payload.startDate,
            "endDate": payload.endDate,
            "createdAt": now,
            "updatedAt": now,
            "camunda": None,
        }
        await self.col.insert_one(doc)
        return doc

    async def get(self, leave_id: str) -> Optional[dict]:
        return await self.col.find_one({"_id": leave_id})

    async def list(self, q: Optional[dict]=None, limit: int=50, skip: int=0) -> Iterable[dict]:
        cursor = self.col.find(q or {}).sort("createdAt", -1).skip(skip).limit(limit)
        return [d async for d in cursor]

    async def set_camunda(self, leave_id: str, instance_key: str, process_id: str):
        await self.col.update_one(
            {"_id": leave_id},
            {"$set": {"camunda": {
                "processInstanceKey": str(instance_key),
                "bpmnProcessId": process_id
            }}}
        )

    async def update_status(self, leave_id: str, status: str, approver_comment: str|None=None):
        update = {
            "status": status,
            "updatedAt": datetime.utcnow(),
        }
        if approver_comment is not None:
            update["camunda.approverComment"] = approver_comment
        await self.col.update_one({"_id": leave_id}, {"$set": update})

    def public(self, doc: dict):
        return to_public(doc)
