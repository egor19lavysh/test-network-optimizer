import json

import click

from src.service import run_solver


@click.group()
def cli():
    pass


@cli.command()
@click.option(
    "--problem-type",
    "problem_type",
    type=click.Choice(["nfp", "dnfp", "mcfp"], case_sensitive=False),
    default="nfp",
    show_default=True,
    help="Type of optimization problem to solve.",
)
@click.option(
    "--n-nodes",
    "n_nodes",
    type=click.IntRange(2, 20),
    default=6,
    show_default=True,
    help="Number of nodes in the generated network.",
)
@click.option(
    "--visualize/--no-visualize",
    default=True,
    show_default=True,
    help="Display the solved network after optimization.",
)
def solve(problem_type: str, n_nodes: int, visualize: bool):
    """Solve a network flow problem and print the result as JSON."""
    result = run_solver(problem_type.lower(), n_nodes, visualize)
    click.echo(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cli()