from fastapi import FastAPI, status, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Any

app = FastAPI()

tasks_db = [
    {
        "id": 1,
        "title": "Thiet ke database Shop AI",
        "description": "Xay dung bang va toi uu index",
        "assignee": "QuyDev",
        "priority": 1,
        "status": "todo",
        "created_at": "2026-07-01T09:00:00Z"
    },
    {
        "id": 2,
        "title": "Code bo API Authen",
        "description": "Trien khai filter verify JWT token",
        "assignee": "FixerQ",
        "priority": 2,
        "status": "done",
        "created_at": "2026-07-01T10:00:00Z"
    }
]


class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any]
    error: Optional[str]
    timestamp: str
    path: str


class TaskCreateSchema(BaseModel):
    title: str
    description: str
    assignee: str
    priority: int


class TaskStatusUpdateSchema(BaseModel):
    status: str


def create_response(
    request: Request,
    status_code: int,
    message: str,
    data=None,
    error=None
):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now().isoformat(),
        path=request.url.path
    )


@app.get("/tasks")
def get_all_tasks(request: Request, status: str = None):

    if status:
        result = []

        for task in tasks_db:
            if task["status"] == status:
                result.append(task)

    else:
        result = tasks_db

    return create_response(
        request,
        status.HTTP_200_OK,
        "Lay danh sach cong viec thanh cong",
        result
    )


@app.post("/tasks")
def create_task(task_in: TaskCreateSchema, request: Request):

    for task in tasks_db:
        if task["title"] == task_in.title:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="ERR-TASK-01: Tieu de cong viec da ton tai"
            )

    new_task = {
        "id": len(tasks_db) + 1,
        "title": task_in.title,
        "description": task_in.description,
        "assignee": task_in.assignee,
        "priority": task_in.priority,
        "status": "todo",
        "created_at": datetime.now().isoformat()
    }

    tasks_db.append(new_task)

    return create_response(
        request,
        status.HTTP_201_CREATED,
        "Khoi tao cong viec moi thanh cong",
        new_task
    )
@app.put("/tasks/{task_id}")
def update_task_status(
    task_id: int,
    status_in: TaskStatusUpdateSchema,
    request: Request
):

    for task in tasks_db:

        if task["id"] == task_id:

            if task["status"] == "done":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="ERR-TASK-04: Cong viec da hoan thanh, khong the cap nhat."
                )

            task["status"] = status_in.status

            return create_response(
                request,
                status.HTTP_200_OK,
                "Cap nhat tien do cong viec thanh cong",
                task
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="ERR-TASK-03: Khong tim thay cong viec."
    )


def calculate_team_metrics():

    total_tasks = len(tasks_db)

    completed_tasks = 0

    for task in tasks_db:
        if task["status"] == "done":
            completed_tasks += 1

    if total_tasks == 0:
        completion_rate = 0
    else:
        completion_rate = (completed_tasks / total_tasks) * 100

    return total_tasks, completed_tasks, completion_rate


@app.get("/tasks/analytics/dashboard")
def get_dashboard_analytics(request: Request):

    total_tasks, completed_tasks, completion_rate = calculate_team_metrics()

    data = {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "completion_rate_percentage": completion_rate
    }

    return create_response(
        request,
        status.HTTP_200_OK,
        "Lay thong ke thanh cong",
        data
    )
@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):

    response = create_response(
        request=request,
        status_code=exc.status_code,
        message="That bai",
        data=None,
        error=exc.detail
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump()
    )


@app.exception_handler(Exception)
def exception_handler(request: Request, exc: Exception):

    response = create_response(
        request=request,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Loi he thong",
        data=None,
        error="Da xay ra loi ngoai le."
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response.model_dump()
    )