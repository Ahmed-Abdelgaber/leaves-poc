import asyncio
from app.camunda.camunda_client import get_zeebe_worker
from app.handlers.leaves import handle_decide_approval, handle_update_leave_status

async def main():
    worker = get_zeebe_worker()
    worker.task(task_type="decide-approval")(handle_decide_approval)
    worker.task(task_type="update-leave-status")(handle_update_leave_status)
    print("Zeebe worker started…")
    await worker.work()

if __name__ == "__main__":
    asyncio.run(main())
