"""Command-line interface."""
import click


@click.command()
@click.version_option()
def main() -> None:
    """eetools."""


if __name__ == "__main__":
    main(prog_name="eetools")  # pragma: no cover
