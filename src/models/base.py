import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
import time

from pyomo.environ import ConcreteModel, SolverFactory

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class SolutionStats:
    """
    Сущность для статистики.
    """
    status: str
    objective_value: float
    solve_time: float
    solver_message: str
    variables: Dict[str, Any]


class BaseNetworkModel(ABC):

    def __init__(self, name: str):
        self.name = name
        self.model: Optional[ConcreteModel] = None
        self.logger = logging.getLogger(f"{__name__}.{name}")

    @abstractmethod
    def build_model(self, data: Dict[str, Any]) -> ConcreteModel:
        pass

    def solve(self, solver_name: str = "appsi_highs", tee: bool = False) -> SolutionStats:
        if self.model is None:
            raise ValueError("Model not built. Call build_model() first.")

        self.logger.info(f"Solving {self.name} using {solver_name}...")
        start_time = time.time()

        solver = SolverFactory(solver_name)
        if not solver.available():
            raise RuntimeError(f"Solver {solver_name} not found.")

        results = solver.solve(self.model, tee=tee)
        elapsed = time.time() - start_time

        term_cond = results.solver.termination_condition.value
        
        obj_val = float(self.model.obj()) if term_cond == 'optimal' else float('inf')

        self.logger.info(
            f"Solution Status: {term_cond} | Obj: {obj_val:.4f} | Time: {elapsed:.3f}s"
        )

        return SolutionStats(
            status=term_cond,
            objective_value=obj_val,
            solve_time=elapsed,
            solver_message=str(results.solver.message),
            variables={}
        )