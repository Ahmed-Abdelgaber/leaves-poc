from fastapi import APIRouter, Query, HTTPException
from app.data.models import LeaveCreate, LeaveOut, StatusUpdate
from app.services.leave_app_service import LeaveAppService

router = APIRouter(prefix="/leaves", tags=["leaves"])
svc = LeaveAppService()

@router.post("", response_model=LeaveOut, status_code=201)
async def create_leave_and_start(payload: LeaveCreate):
    """Create a leave and immediately start the Camunda workflow."""
    return await svc.create_and_start(payload)

@router.get("", response_model=list[LeaveOut])
async def list_leaves(employeeId: str|None=None, status: str|None=None,
                      limit: int=Query(50, ge=1, le=200), skip: int=Query(0, ge=0)):
    return await svc.list_leaves(employeeId=employeeId, status=status, limit=limit, skip=skip)

@router.get("/{leave_id}", response_model=LeaveOut)
async def get_leave(leave_id: str):
    return await svc.get(leave_id)

@router.patch("/{leave_id}/status", response_model=LeaveOut)
async def update_status(leave_id: str, body: StatusUpdate):
    return await svc.manual_update_status(leave_id, body.status, None)

@router.get("/{leave_id}/engine-status")
async def get_engine_status(leave_id: str):
    return await svc.engine_status(leave_id)

@router.post("/{leave_id}/start-approval")
async def start_approval(leave_id: str):
    doc = await svc.repo.get(leave_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Leave not found")
    try:
        key = await svc.flow.start_leave_approval(doc)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Workflow unavailable: {e}")
    await svc.repo.set_camunda(leave_id, key, "leave_approval")
    return {"processInstanceKey": key}

@router.post("/{leave_id}/approve")
async def approve_leave(leave_id: str, comment: str | None = None):
    return await svc.send_approval(leave_id, approved=True, comment=comment)

@router.post("/{leave_id}/reject")
async def reject_leave(leave_id: str,  comment: str | None = None):
    return await svc.send_approval(leave_id, approved=False, comment=comment)