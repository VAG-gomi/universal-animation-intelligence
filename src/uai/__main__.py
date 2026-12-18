"""Allow `python -m uai ...` as well as `python -m uai.cli ...`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
