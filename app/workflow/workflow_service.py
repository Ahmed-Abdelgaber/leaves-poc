from typing import Dict, Any
from pyzeebe.errors.zeebe_errors import ZeebeGatewayUnavailableError
from app.camunda.camunda_client import get_zeebe_client
from app.camunda.operate_client import OperateClient

BPMN_PROCESS_ID = "leave_approval"   # must match your BPMN "BPMN process id"

class WorkflowService:
    def __init__(self):
        self.client = get_zeebe_client()

    async def start_leave_approval(self, doc: dict) -> str:
        """Start Camunda process; return process instance key (as str)."""
        try:
            res = await self.client.run_process(
                BPMN_PROCESS_ID,
                variables={
                    "leaveId": doc["_id"],
                    "employeeId": doc["employeeId"],
                    "type": doc["type"],
                    "startDate": doc["startDate"].isoformat(),
                    "endDate": doc["endDate"].isoformat(),
                    "reason": doc.get("reason"),
                },
            )
        except ZeebeGatewayUnavailableError as e:
            # bubble up a friendly error; API layer will map to 503
            raise e
        instance_key = getattr(res, "process_instance_key", None) or str(res)
        return str(instance_key)

    # Placeholders for future Operate-backed queries:
    async def get_instance_status(self, instance_key: str) -> dict:
        # With Operate: call its API. For now: "unknown" engine status.
        return {"instanceKey": str(instance_key), "engineStatus": "UNKNOWN"}

    async def publish_approval_decision(self, leave_id: str, approved: bool, comment: str | None = None):
    # publish a message that correlates to the waiting instance by leaveId
        await self.client.publish_message(
            name="LEAVE_APPROVAL",
            correlation_key=leave_id,
            variables={"approved": approved, "approverComment": comment or ""},
            # time_to_live_in_milliseconds is optional in pyzeebe v4; default is fine
        )
        
    async def get_engine_status_by_key(self, instance_key: str | int) -> dict:
        oc = OperateClient()
        try:
            await oc.login_cookie()  # dev-only cookie auth
            inst = await oc.get_process_instance(instance_key)      # /v1/process-instances/{key}
            stats = await oc.get_statistics(instance_key)           # /v1/process-instances/{key}/statistics
            # Optionally load variables:
            # vars_res = await oc.search_variables(instance_key)    # /v1/variables/search
            # variables = vars_res.get("items", [])
            variables = None
        finally:
            await oc.close()

        # Build a concise, friendly shape
        active_nodes = [
            {
                "id": s.get("flowNodeId"),
                "name": s.get("flowNodeName"),
                "type": s.get("flowNodeType"),
                "active": s.get("active"),
                "incidents": s.get("incidents"),
                "completed": s.get("completed"),
            }
            for s in (stats or []) if s.get("active", 0) or s.get("incidents", 0)
        ]

        return {
            "key": str(inst.get("key")),
            "bpmnProcessId": inst.get("bpmnProcessId"),
            "processVersion": inst.get("processVersion"),
            "state": inst.get("state"),                  # ACTIVE | COMPLETED | CANCELED | ...
            "startDate": inst.get("startDate"),
            "endDate": inst.get("endDate"),
            "activeFlowNodes": active_nodes,
            "variables": variables,                      # None by default; enable if needed
        }