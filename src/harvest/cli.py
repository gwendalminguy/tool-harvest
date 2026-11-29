"""
harvest/cli.py
Module containing command-line interface functions.
"""
from harvest.sources.registry import get_source_fn
from harvest.utils import parse_options, validate_options

import asyncio
import typer

app = typer.Typer()


def get_handler(source: str, fn: str):
    """
    Retrieve the handler for the right source.
    """
    try:
        return get_source_fn(
            source=source,
            fn=fn,
        )
    except ValueError as error:
        raise typer.BadParameter(str(error))


@app.command()
def discover(
    source: str = typer.Argument(help="Source to search a title on."),
    query: str = typer.Argument(help="Title to search for."),
    options: list[str] = typer.Option([], "--option", "-o", help="Source-specific options."),
) -> None:
    """
    Discover all available notices for a query from a source.
    """
    handler = get_handler(
        source=source,
        fn="discover",
    )

    parsed_options = parse_options(options)

    try:
        validate_options(handler, parsed_options)
    except ValueError as error:
        raise typer.BadParameter(str(error))

    try:
        asyncio.run(handler(
            query=query,
            **parsed_options,
        ))
    except ValueError as error:
        raise typer.BadParameter(str(error))


@app.command()
def process(
    source: str = typer.Argument(help="Source to retrieve notices from."),
    query: str = typer.Argument(help="Title to process notices."),
    limit: int | None = typer.Option(None, "--limit", "-l", help="Number of notices to process."),
) -> None:
    """
    Fetch and save all notices for a query from a source.
    """
    handler = get_handler(
        source=source,
        fn="process",
    )

    asyncio.run(handler(
        query=query,
        limit=limit,
    ))
