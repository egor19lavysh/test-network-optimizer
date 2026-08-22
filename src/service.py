from .data.generators import generate_nfp_data, generate_dnfp_data, generate_mcfp_data
from .models.nfp import NFPModel
from .models.dnfp import DNFPModel
from .models.mcfp import MCFPModel
from .visualisation.plots import plot_network_flow

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_solver(problem_type: str, n_nodes: int, visualize: bool) -> dict:
    """Unified solver runner for all problem types."""
    logger.info(f"=== Starting {problem_type.upper()} solver ===")
    
    if problem_type == "nfp":
        data = generate_nfp_data(n_nodes=n_nodes)
        model = NFPModel()
        model.build_model(data)
        stats = model.solve()
        
        if visualize and stats.status == "optimal":
            flows = {(i,j): model.model.x[i,j].value 
                     for i,j in model.model.ARCS}
            caps = {(i,j): model.model.capacity[i,j] 
                    for i,j in model.model.ARCS}
            plot_network_flow(data["nodes"], data["arcs"], flows, 
                            "NFP Solution", caps)
            
    elif problem_type == "dnfp":
        data = generate_dnfp_data(n_nodes=min(n_nodes, 4), n_periods=3)
        model = DNFPModel()
        model.build_model(data)
        stats = model.solve()
        
        if visualize and stats.status == "optimal":
            # For DNFP, visualize first period only for clarity
            first_period_arcs = [a for a in data["arcs"] if a[0][1] == 0]
            flows = {a: model.model.x[a].value for a in first_period_arcs}
            nodes_p0 = [n for n in data["node_requirements"].keys() if n[1] == 0]
            plot_network_flow(nodes_p0, first_period_arcs, flows, 
                            "DNFP Solution (Period 0)")
                            
    elif problem_type == "mcfp":
        data = generate_mcfp_data(n_nodes=n_nodes, n_commodities=3)
        model = MCFPModel()
        model.build_model(data)
        stats = model.solve()
        
        if visualize and stats.status == "optimal":
            # Show aggregate flow
            agg_flows = {}
            for i, j in data["arcs"]:
                total = sum(model.model.f[k,i,j].value 
                           for k in model.model.COMMODITIES)
                agg_flows[(i,j)] = total
            plot_network_flow(data["nodes"], data["arcs"], agg_flows,
                            f"MCFP Solution (γ={stats.objective_value:.3f})",
                            data["capacities"])
    else:
        raise ValueError(f"Unknown problem type: {problem_type}")
    
    return {
        "problem": problem_type,
        "status": stats.status,
        "objective": stats.objective_value,
        "solve_time_sec": round(stats.solve_time, 4)
    }

