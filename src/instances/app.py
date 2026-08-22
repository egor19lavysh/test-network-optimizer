"""Main entry point with CLI and FastAPI interface."""
import click
import logging
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from enum import Enum
from ..service import run_solver

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Test Optimizer")

class ModelEnum(str, Enum):
    nfp = 'nfp'
    dnfp = 'dnfp'
    mcfp = 'mcfp'


class SolveRequest(BaseModel):
    problem_type: ModelEnum
    n_nodes: int = 6
    visualize: bool = True


@app.post("/solve")
async def solve_problem(request: SolveRequest):
    try:
        result = run_solver(
            request.problem_type, 
            request.n_nodes, 
            request.visualize
        )
        return result
    except Exception as e:
        logger.error(f"Error solving {request.problem_type}: {e}")
        raise HTTPException(status_code=400, detail=str(e))

