from __future__ import annotations

from .cli_registry import build_parser
from .config import load_config
from .console import configure_color, error, warning


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = load_config()
    args.config = config
    configure_color(getattr(args, "color", None) or config.color)
    try:
        return int(args.func(args) or 0)
    except KeyboardInterrupt:
        warning("Cancelled.")
        return 130
    except Exception as exc:
        error(str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
