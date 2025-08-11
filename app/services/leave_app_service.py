from typing import Iterable, Optional
from fastapi import HTTPException
from app.repositories.leaves_repo import LeavesRepo
from app.workflow.workflow_service import WorkflowService

class LeaveAppService:
    def __init__(self):
        self.repo = LeavesRepo()
        self.flow = WorkflowService()

    async def create_and_start(self, payload) -> dict:
        doc = await self.repo.create(payload)
        try:
            instance_key = await self.flow.start_leave_approval(doc)
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Workflow unavailable: {e}")
        await self.repo.set_camunda(doc["_id"], instance_key, "leave_approval")
        return self.repo.public(doc)

    async def manual_update_status(self, leave_id: str, status: str, comment: str|None=None) -> dict:
        doc = await self.repo.get(leave_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Leave not found")
        await self.repo.update_status(leave_id, status, comment)
        updated = await self.repo.get(leave_id)
        return self.repo.public(updated)

    async def get(self, leave_id: str) -> dict:
        doc = await self.repo.get(leave_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Leave not found")
        return self.repo.public(doc)

    async def list_leaves(self, **filters) -> list[dict]:
        q = {}
        if filters.get("employeeId"):
            q["employeeId"] = filters["employeeId"]
        if filters.get("status"):
            q["status"] = filters["status"]
        items = await self.repo.list(q=q, limit=filters.get("limit", 50), skip=filters.get("skip", 0))
        return [self.repo.public(d) for d in items]
    
    async def send_approval(self, leave_id: str, approved: bool, comment: str | None):
        doc = await self.repo.get(leave_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Leave not found")
        await self.flow.publish_approval_decision(leave_id, approved, comment)
        return {"sent": True}
        
    async def engine_status(self, leave_id: str) -> dict:
        doc = await self.repo.get(leave_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Leave not found")
        cam = doc.get("camunda") or {}
        key = cam.get("processInstanceKey")
        if not key:
            raise HTTPException(status_code=409, detail="No process instance for this leave")
        return await self.flow.get_engine_status_by_key(key)
