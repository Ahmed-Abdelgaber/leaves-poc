from typing import Optional
from datetime import datetime
from app.repositories.leaves_repo import LeavesRepo
from app.logic.approval_rules import decide


async def handle_update_leave_status(leaveId: str, targetStatus: str, approverComment: Optional[str] = None):
    repo = LeavesRepo()   
    await repo.update_status(leaveId, targetStatus, approverComment)
    return {"dbUpdated": True}

# --- NEW: automated decision ---
async def handle_decide_approval(leaveId: str):
    repo = LeavesRepo()
    doc = await repo.get(leaveId)
    if not doc:
        return {"approved": False, "approverComment": "Leave not found"}
    approved, comment = decide(doc)
    return {"approved": approved, "approverComment": comment}