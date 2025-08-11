from pyzeebe import (
    ZeebeClient,
    ZeebeWorker,
    create_insecure_channel,
)

def get_zeebe_client() -> ZeebeClient:
    return ZeebeClient(create_insecure_channel())

def get_zeebe_worker() -> ZeebeWorker:
    return ZeebeWorker(create_insecure_channel())
