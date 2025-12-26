import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__))) 
from fastapi import FastAPI
from routers.execute import router as execute_router
from core.routers import approvals
from routers import approvals_execute

app = FastAPI(title="Secure AI OS")

app.include_router(execute_router)
app.include_router(approvals.router)
app.include_router(approvals_execute.router)