from typing import Dict, Any
from pyomo.environ import (
    ConcreteModel, Set, Param, Var, Objective, Constraint, 
    minimize, NonNegativeReals
)
from pyomo.core.base.constraint import Constraint as ConstraintBase

from .base import BaseNetworkModel


class DNFPModel(BaseNetworkModel):
    """
    DNFP-модель.
    """

    def __init__(self):
        super().__init__("DNFP")

    def build_model(self, data: Dict[str, Any]) -> ConcreteModel:
        m = ConcreteModel(name=self.name)
        
        time_nodes = list(data["node_requirements"].keys())
        m.TIME_NODES = Set(initialize=time_nodes)
        m.ARCS = Set(initialize=data["arcs"])
        
        cost_dict = {arc: data["arc_params"][arc]["cost"] for arc in data["arcs"]}
        cap_dict = {arc: data["arc_params"][arc]["capacity"] for arc in data["arcs"]}
        req_dict = data["node_requirements"]
        
        m.cost = Param(m.ARCS, initialize=cost_dict)
        m.capacity = Param(m.ARCS, initialize=cap_dict)
        m.requirement = Param(m.TIME_NODES, initialize=req_dict)
        
        m.x = Var(m.ARCS, domain=NonNegativeReals, 
                  bounds=lambda m, *args: (0, m.capacity[args]))
        
        m.obj = Objective(
            expr=sum(m.cost[a] * m.x[a] for a in m.ARCS),
            sense=minimize
        )
        
        out_arcs = {n: [] for n in time_nodes}
        in_arcs = {n: [] for n in time_nodes}
        for arc in data["arcs"]:
            u, v = arc
            if u in out_arcs:
                out_arcs[u].append(arc)
            if v in in_arcs:
                in_arcs[v].append(arc)
                
        m._out_arcs = out_arcs
        m._in_arcs = in_arcs
        
        def dyn_balance_rule(m, *node_args):
            node_tuple = node_args if len(node_args) > 1 else node_args[0]
            
            out_list = m._out_arcs.get(node_tuple, [])
            in_list = m._in_arcs.get(node_tuple, [])
            req = m.requirement[node_tuple]
            
            if not out_list and not in_list:
                if req == 0:
                    return ConstraintBase.Feasible
                else:
                    return ConstraintBase.Infeasible
            
            out_flow = sum(m.x[a] for a in out_list) if out_list else 0
            in_flow = sum(m.x[a] for a in in_list) if in_list else 0
            
            return out_flow - in_flow == req
            
        m.dyn_balance = Constraint(m.TIME_NODES, rule=dyn_balance_rule)
        
        self.model = m
        self.logger.info(
            f"DNFP Model built: {len(m.TIME_NODES)} time-nodes, {len(m.ARCS)} dynamic arcs"
        )
        return m