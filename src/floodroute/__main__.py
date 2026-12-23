"""Allow ``python -m floodroute`` to run the CLI."""

from floodroute.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
