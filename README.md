# 🛫 Leave POC — FastAPI · MongoDB · Camunda 8

A compact proof-of-concept for submitting leave requests, running an approval **workflow** (automated or via API signal), and persisting results in MongoDB. Clean layers, tiny handlers, and one-command runs.

---

## ✨ Features

- **Create leave** → instantly starts a **Camunda 8** process
- **Two approval paths**
  - **Auto**: service task decides using simple rules
  - **Signal**: process **waits** at a **Message Catch Event** until your API approves/rejects
- **Workers** complete service tasks and update MongoDB
- **(Optional)** Query **real engine status** via **Operate** REST

---

## 🧱 Tech

- **API**: FastAPI (Uvicorn)
- **DB**: MongoDB Atlas (Motor)
- **Workflow**: Camunda 8 (Zeebe), BPMN modeled in Camunda Modeler
- **Worker**: pyzeebe
- **Operate (optional)**: REST via httpx

---

## 🗂️ Project structure

```md
leaves-poc/
├─ 📁 bpmn/
│ └─ 🗺️ leave_approval.bpmn
├─ 📁 app/
│ ├─ 🧩 main.py
│ ├─ 📁 camunda/
│ │ ├─ 🧰 **init**.py
│ │ ├─ 🔌 camunda_client.py
│ │ ├─ 🔭 operate_client.py
│ │ └─ 🏭 zeebe_worker.py
│ ├─ 📁 data/
│ │ ├─ 🧰 **init**.py
│ │ ├─ 🗄️ db.py
│ │ └─ 🧱 models.py
│ ├─ 📁 handlers/
│ │ ├─ 🧰 **init**.py
│ │ └─ 🛠️ leaves.py
│ ├─ 📁 logic/
│ │ ├─ 🧰 **init**.py
│ │ └─ 🧠 approval.py
│ ├─ 📁 repositories/
│ │ ├─ 🧰 **init**.py
│ │ └─ 🗃️ leaves_repo.py
│ ├─ 📁 routers/
│ │ ├─ 🧰 **init**.py
│ │ └─ 🚏 leaves.py
│ ├─ 📁 services/
│ │ ├─ 🧰 **init**.py
│ │ └─ 🎯 leave_app_service.py
│ └─ 📁 workflow/
│ ├─ 🧰 **init**.py
│ └─ 🔁 workflow_service.py
├─ 📁 scripts/
│ ├─ 🚀 deploy_bpmn.py
│ └─ 🤹 poc.sh
├─ 🧾 camunda-min.yml
├─ 🧰 Makefile
├─ 📦 requirements.txt
└─ 📖 README.md
```

---

## 🧭 Workflow (BPMN)

**Process ID**: `leave_approval`

- **Start** → `Decide Approval (Auto)` (task type: `decide-approval`)
- **Gateway**:
  - **approved = true** → `update-leave-status` (APPROVED) → **End**
  - **approved = false** → **Message Catch** (correlation key `= leaveId`)
    - After your API publishes a message that sets `approved` (and optional `approverComment`):
      - **true** → `update-leave-status` (APPROVED) → **End**
      - **false** → `update-leave-status` (REJECTED) → **End**

**Service task types**

- `decide-approval`
- `update-leave-status`

---

## ⚙️ Configuration

- **Mongo** connection: `data/db.py`
- **Zeebe** gateway: `camunda/camunda_client.py` (default `localhost:26500`)
- **Operate** base URL (optional): `camunda/operate_client.py` (default `http://localhost:8080`)

---

## 🚀 Run

### 0) Install (WSL/Ubuntu or Linux)

```bash
make install
```

### 1) Start Docker Containers

```bash
make camunda-up-min
```

### 2) Deploy BPMN

```bash
make deploy
```

### 3) Start services

```bash
make run-worker         # Zeebe worker
make run-api            # FastAPI at http://localhost:8000
```

Open **http://localhost:8000/docs**.

---

## 🔌 API overview

- `POST /leaves` — Create a leave **and** start the workflow
- `GET /leaves` — List leaves (filters: `employeeId`, `status`)
- `GET /leaves/{id}` — Get a leave
- `PATCH /leaves/{id}/status` — Manual override (for testing/admin)
- `POST /leaves/{id}/start-approval` — Start the workflow manually
- `POST /leaves/{id}/approve` — Publish approval message (correlates via `leaveId`)
- `POST /leaves/{id}/reject` — Publish rejection message
- `GET /leaves/{id}/engine-status` — **(optional)** Real engine state via Operate

---

## 📦 Make commands

```bash
make install           # venv + deps
make camunda-up-min #start docker containers
make deploy            # deploy all BPMN in /bpmn
make run-worker        # start Zeebe worker (fg)
make run-api           # start FastAPI (fg)
make health            # GET /health
```
