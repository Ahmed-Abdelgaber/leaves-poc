from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field
from uuid import uuid4

LeaveType = Literal["ANNUAL","SICK","UNPAID","OTHER"]
LeaveStatus = Literal["PENDING","APPROVED","REJECTED","CANCELLED"]

class LeaveCreate(BaseModel):
    employeeId: str = Field(..., min_length=1)
    type: LeaveType
    startDate: datetime
    endDate: datetime
    reason: Optional[str] = None

class LeaveOut(BaseModel):
    id: str
    employeeId: str
    type: LeaveType
    status: LeaveStatus
    reason: Optional[str] = None
    startDate: datetime
    endDate: datetime
    createdAt: datetime
    updatedAt: datetime
    approvalMessage: Optional[str] = None

class StatusUpdate(BaseModel):
    status: LeaveStatus

def to_public(doc: dict) -> LeaveOut:
    cam = doc.get("camunda") or {}
    return LeaveOut(
        id=str(doc["_id"]),
        employeeId=doc["employeeId"],
        type=doc["type"],
        status=doc["status"],
        reason=doc.get("reason"),
        startDate=doc["startDate"],
        endDate=doc["endDate"],
        createdAt=doc["createdAt"],
        updatedAt=doc["updatedAt"],
        approvalMessage=cam.get("approvalMessage")
    )

def new_doc(payload: LeaveCreate) -> dict:
    now = datetime.utcnow()
    return {
        "_id": str(uuid4()),
        "employeeId": payload.employeeId,
        "type": payload.type,
        "status": "PENDING",
        "reason": payload.reason,
        "startDate": payload.startDate,
        "endDate": payload.endDate,
        "createdAt": now,
        "updatedAt": now,
        # reserved for later (Camunda 8)
        "camunda": None,
    }
