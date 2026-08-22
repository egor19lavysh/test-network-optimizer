import random
from typing import Dict, List, Tuple, Any
import networkx as nx


def generate_nfp_data(
    n_nodes: int = 6, 
    density: float = 0.4, 
    seed: int = 42
) -> Dict[str, Any]:
    """
    Исходные данные для NFP
    """

    random.seed(seed)
    G = nx.gnp_random_graph(n_nodes, density, directed=True, seed=seed)
    
    nodes = list(G.nodes())
    arcs = [(i, j) for i, j in G.edges()]
    
    arc_params = {
        (i, j): {
            "cost": random.randint(1, 10),
            "capacity": random.randint(5, 20),
            "lower_bound": 0
        } for i, j in arcs
    }
    
    requirements = [random.randint(-10, 10) for _ in nodes]
    diff = sum(requirements)
    requirements[0] -= diff
    
    node_req = {n: r for n, r in zip(nodes, requirements)}

    return {
        "nodes": nodes,
        "arcs": arcs,
        "arc_params": arc_params,
        "node_requirements": node_req
    }


import random
from typing import Any, Dict, Tuple

import networkx as nx


NodeTime = Tuple[int, int]
Arc = Tuple[NodeTime, NodeTime]


def generate_dnfp_data(
    n_nodes: int = 4,
    n_periods: int = 3,
    density: float = 0.5,
    seed: int = 42,
) -> Dict[str, Any]:
    if n_nodes < 2:
        raise ValueError("n_nodes must be at least 2.")

    if n_periods < 1:
        raise ValueError("n_periods must be at least 1.")

    if not 0.0 <= density <= 1.0:
        raise ValueError("density must be between 0 and 1.")

    rng = random.Random(seed)


    graph = nx.gnp_random_graph(
        n=n_nodes,
        p=density,
        seed=seed,
        directed=True,
    )

    base_arcs = list(graph.edges())


    arcs: list[Arc] = []
    arc_params: Dict[Arc, Dict[str, float]] = {}


    # (u, t) -> (v, t + transit_time)
    for u, v in base_arcs:
        transit_time = rng.choice([0, 1])

        for t in range(n_periods):
            destination_time = t + transit_time

            if destination_time >= n_periods:
                continue

            arc: Arc = (
                (u, t),
                (v, destination_time),
            )

            capacity = rng.randint(5, 15)
            cost = rng.randint(1, 10)

            arcs.append(arc)
            arc_params[arc] = {
                "cost": cost,
                "capacity": capacity,
                "transit_time": transit_time,
            }

    # (i, t) -> (i, t + 1)
    for t in range(n_periods - 1):
        for node in range(n_nodes):
            arc: Arc = (
                (node, t),
                (node, t + 1),
            )

            arcs.append(arc)
            arc_params[arc] = {
                "cost": 1,
                "capacity": 50,
                "transit_time": 1,
            }

    generated_flows: Dict[Arc, float] = {}

    for arc in arcs:
        capacity = arc_params[arc]["capacity"]

        
        flow = rng.uniform(0.0, 0.8 * capacity)

        generated_flows[arc] = flow


    time_nodes = [
        (node, period)
        for period in range(n_periods)
        for node in range(n_nodes)
    ]

    node_requirements: Dict[NodeTime, float] = {
        node: 0.0
        for node in time_nodes
    }

    for (source, destination), flow in generated_flows.items():

        node_requirements[source] += flow
        node_requirements[destination] -= flow

    _validate_generated_flow(
        arcs=arcs,
        arc_params=arc_params,
        generated_flows=generated_flows,
        node_requirements=node_requirements,
    )

    return {
        "nodes_per_period": n_nodes,
        "periods": list(range(n_periods)),
        "arcs": arcs,
        "arc_params": arc_params,
        "node_requirements": node_requirements,
        "generated_flows": generated_flows,
    }


def _validate_generated_flow(
    arcs: list[Arc],
    arc_params: Dict[Arc, Dict[str, float]],
    generated_flows: Dict[Arc, float],
    node_requirements: Dict[NodeTime, float],
    tolerance: float = 1e-9,
) -> None:
    for arc in arcs:
        if arc not in generated_flows:
            raise ValueError(
                f"No generated flow found for arc {arc}."
            )

        flow = generated_flows[arc]
        capacity = arc_params[arc]["capacity"]

        if flow < -tolerance:
            raise ValueError(
                f"Negative flow detected on arc {arc}: {flow}"
            )

        if flow > capacity + tolerance:
            raise ValueError(
                f"Flow exceeds capacity on arc {arc}: "
                f"flow={flow}, capacity={capacity}"
            )

    divergence: Dict[NodeTime, float] = {
        node: 0.0
        for node in node_requirements
    }

    for (source, destination), flow in generated_flows.items():
        divergence[source] += flow
        divergence[destination] -= flow

    for node, requirement in node_requirements.items():
        actual = divergence[node]

        if abs(actual - requirement) > tolerance:
            raise ValueError(
                f"Flow balance violation at node {node}: "
                f"actual={actual}, requirement={requirement}"
            )

    total_requirement = sum(node_requirements.values())

    if abs(total_requirement) > tolerance:
        raise ValueError(
            "Global flow balance is violated: "
            f"sum(requirements)={total_requirement}"
        )

def generate_mcfp_data(
    n_nodes: int = 6,
    n_commodities: int = 3,
    density: float = 0.5,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Исходные данные для MCFP
    """

    random.seed(seed)
    G = nx.gnp_random_graph(n_nodes, density, directed=True, seed=seed)
    
    arcs = list(G.edges())
    capacities = {a: random.randint(5, 20) for a in arcs}
    
    commodities = []
    for k in range(n_commodities):
        o, d = random.sample(list(G.nodes()), 2)
        demand = random.randint(1, 10)
        commodities.append({"id": k, "source": o, "sink": d, "demand": demand})
        
    return {
        "nodes": list(G.nodes()),
        "arcs": arcs,
        "capacities": capacities,
        "commodities": commodities
    }