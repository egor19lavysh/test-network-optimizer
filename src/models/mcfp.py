from typing import Dict, Any
from pyomo.environ import (
    ConcreteModel, Set, Param, Var, Objective, Constraint, 
    maximize, NonNegativeReals
)

from .base import BaseNetworkModel


class MCFPModel(BaseNetworkModel):
    """
    MCFP-модель.
    """

    def __init__(self):
        super().__init__("MCFP")

    def build_model(self, data: Dict[str, Any]) -> ConcreteModel:
        m = ConcreteModel(name=self.name)
        
        m.NODES = Set(initialize=data["nodes"])
        m.ARCS = Set(initialize=data["arcs"])
        m.COMMODITIES = Set(initialize=[c["id"] for c in data["commodities"]])
        
        m.capacity = Param(m.ARCS, initialize=data["capacities"])
        
        comm_map = {c["id"]: c for c in data["commodities"]}
        m.source = Param(m.COMMODITIES, initialize={k: v["source"] for k,v in comm_map.items()})
        m.sink = Param(m.COMMODITIES, initialize={k: v["sink"] for k,v in comm_map.items()})
        m.demand = Param(m.COMMODITIES, initialize={k: v["demand"] for k,v in comm_map.items()})
        
        m.gamma = Var(domain=NonNegativeReals, bounds=(0, None))
        m.f = Var(m.COMMODITIES, m.ARCS, domain=NonNegativeReals)
        
        m.obj = Objective(expr=m.gamma, sense=maximize)
        
        def cap_rule(m, i, j):
            return sum(m.f[k, i, j] for k in m.COMMODITIES) <= m.capacity[i, j]
        m.arc_capacity = Constraint(m.ARCS, rule=cap_rule)
        
        def conservation_rule(m, k, node):
            src = m.source[k]
            snk = m.sink[k]
            dem = m.demand[k]
            
            out = sum(m.f[k, i, j] for i, j in m.ARCS if i == node)
            inp = sum(m.f[k, i, j] for i, j in m.ARCS if j == node)
            
            if node == src:
                return out - inp == m.gamma * dem
            elif node == snk:
                return out - inp == -m.gamma * dem
            else:
                return out - inp == 0
                
        m.flow_cons = Constraint(m.COMMODITIES, m.NODES, rule=conservation_rule)
        
        self.model = m
        self.logger.info(
            f"MCFP Model built: {len(m.NODES)} nodes, {len(m.ARCS)} arcs, "
            f"{len(m.COMMODITIES)} commodities"
        )
        return m