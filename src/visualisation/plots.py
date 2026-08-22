import matplotlib.pyplot as plt
import networkx as nx
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def plot_network_flow(
    nodes: list,
    arcs: list,
    flows: Dict[tuple, float],
    title: str = "Network Flow Solution",
    capacities: Optional[Dict[tuple, float]] = None
) -> None:
    G = nx.DiGraph()
    G.add_nodes_from(nodes)
    G.add_edges_from(arcs)
    
    pos = nx.spring_layout(G, seed=42)
    
    edge_widths = []
    edge_colors = []
    labels = {}
    
    for u, v in arcs:
        flow_val = flows.get((u, v), 0)
        cap_val = capacities.get((u, v), 1) if capacities else 1
        
        width = max(0.5, min(5.0, flow_val / max(cap_val, 1) * 5))
        edge_widths.append(width)
        
        util = flow_val / max(cap_val, 1)
        color = plt.cm.RdYlGn_r(min(util, 1.0))
        edge_colors.append(color)
        
        if flow_val > 0.01:
            labels[(u, v)] = f"{flow_val:.1f}"
    
    plt.figure(figsize=(12, 8))
    nx.draw_networkx_nodes(G, pos, node_size=700, node_color='lightblue')
    nx.draw_networkx_labels(G, pos, font_size=10)
    nx.draw_networkx_edges(
        G, pos, width=edge_widths, edge_color=edge_colors, 
        arrows=True, arrowsize=20
    )
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=8)
    
    plt.title(title, fontsize=14)
    plt.axis('off')
    plt.tight_layout()
    plt.savefig("flow_solution.png", dpi=150)
    plt.show()
    logger.info("Flow visualization saved to flow_solution.png")