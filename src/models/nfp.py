from typing import Dict, Any
from pyomo.environ import (
    ConcreteModel, Set, Param, Var, Objective, Constraint, 
    minimize, NonNegativeReals
)

from .base import BaseNetworkModel


class NFPModel(BaseNetworkModel):
    """
    NFP-модель.
    """

    def __init__(self):
        super().__init__("NFP")

    def build_model(self, data: Dict[str, Any]) -> ConcreteModel:
        m = ConcreteModel(name=self.name)
        
        m.NODES = Set(initialize=data["nodes"])
        m.ARCS = Set(initialize=data["arcs"])
        
        m.cost = Param(m.ARCS, initialize=lambda m, i, j: data["arc_params"][(i,j)]["cost"])
        m.capacity = Param(m.ARCS, initialize=lambda m, i, j: data["arc_params"][(i,j)]["capacity"])
        m.requirements = Param(m.NODES, initialize=data["node_requirements"])
        
        m.x = Var(m.ARCS, domain=NonNegativeReals, bounds=lambda m, i, j: (0, m.capacity[i,j]))
        
        m.obj = Objective(
            expr=sum(m.cost[i,j] * m.x[i,j] for i,j in m.ARCS),
            sense=minimize
        )
        
        def flow_balance_rule(m, node):
            out_flow = sum(m.x[i,j] for i,j in m.ARCS if i == node)
            in_flow = sum(m.x[i,j] for i,j in m.ARCS if j == node)
            return out_flow - in_flow == m.requirements[node]
            
        m.flow_balance = Constraint(m.NODES, rule=flow_balance_rule)
        
        self.model = m
        self.logger.info(f"NFP Model built: {len(m.NODES)} nodes, {len(m.ARCS)} arcs")
        return m