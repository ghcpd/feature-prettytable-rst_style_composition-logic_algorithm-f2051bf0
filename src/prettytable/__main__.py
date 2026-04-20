from __future__ import annotations

import argparse
import sys
from pathlib import Path

from prettytable import PrettyTable, TableStyle, from_csv, from_json
from prettytable.colortable import ColorTable, Theme, Themes

FIELD_NAMES = ["City Name", "Area", "Population", "Annual Rainfall"]
ROWS = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
    ["Sydney", 2058, 4336374, 1214.8],
]

VALID_FORMATS = ("text", "html", "json", "csv", "latex", "rst", "mediawiki")

STYLE_MAP = {s.name.lower(): s for s in TableStyle}

INPUT_EXTENSION_MAP = {
    ".csv": "csv",
    ".json": "json",
    ".html": "html",
    ".htm": "html",
}

OUTPUT_EXTENSION_MAP = {
    ".html": "html",
    ".htm": "html",
    ".json": "json",
    ".csv": "csv",
    ".tex": "latex",
    ".latex": "latex",
    ".rst": "rst",
    ".wiki": "mediawiki",
    ".txt": "text",
}


def _load_table_from_file(filepath: str, **kwargs) -> PrettyTable:
    """Load a table from a CSV, JSON, or HTML file.

    The file format is auto-detected from the extension.

    Arguments:
        filepath: Path to the input file
        **kwargs: Additional arguments passed to the table constructor

    Returns:
        A PrettyTable instance loaded from the file
    """
    path = Path(filepath)
    ext = path.suffix.lower()
    input_format = INPUT_EXTENSION_MAP.get(ext)

    if input_format is None:
        msg = (
            f"Unsupported input file extension '{ext}'. "
            f"Supported: {', '.join(sorted(INPUT_EXTENSION_MAP.keys()))}"
        )
        raise ValueError(msg)

    if input_format == "csv":
        return from_csv(path, **kwargs)
    elif input_format == "json":
        return from_json(path.read_text(encoding="utf-8"), **kwargs)
    elif input_format == "html":
        from prettytable import from_html_one

        return from_html_one(path.read_text(encoding="utf-8"), **kwargs)
    else:
        msg = f"Unsupported input format: {input_format}"
        raise ValueError(msg)


def _detect_output_format(filepath: str, default: str = "text") -> str:
    """Detect the output format from a file extension.

    Arguments:
        filepath: Path to the output file
        default: Default format if extension is not recognized

    Returns:
        The detected format string
    """
    ext = Path(filepath).suffix.lower()
    return OUTPUT_EXTENSION_MAP.get(ext, default)


def _build_table(
    field_names: list[str],
    rows: list[list],
    *,
    sort_by: str | None = None,
    fields: list[str] | None = None,
    no_header: bool = False,
    style: str | None = None,
    compose_styles: list[str] | None = None,
    align: str | None = None,
) -> PrettyTable:
    """Build a PrettyTable from the given data and configuration options.

    Arguments:
        field_names: Column header names
        rows: Data rows
        sort_by: Optional field name to sort by
        fields: Optional list of field names to display
        no_header: If True, hide the header row
        style: Optional style name (e.g. 'markdown', 'rst', 'double_border')
        compose_styles: Optional list of style names to layer on top of each other
        align: Optional alignment ('l', 'c', or 'r') for all columns
    """
    table = PrettyTable()
    table.field_names = field_names
    for row in rows:
        table.add_row(row)

    if style is not None:
        table.set_style(style)

    if compose_styles is not None:
        for i, s in enumerate(compose_styles):
            table.set_style(s, compose=(i > 0))

    if sort_by is not None:
        table.sortby = sort_by

    if fields is not None:
        table.fields = fields

    if no_header:
        table.header = False

    if align is not None:
        table.align = align

    return table


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments for the prettytable CLI."""
    parser = argparse.ArgumentParser(
        prog="python -m prettytable",
        description="Display demo tables using prettytable.",
    )
    parser.add_argument(
        "--input",
        default=None,
        metavar="FILE",
        dest="input_file",
        help="Read table data from a CSV, JSON, or HTML file",
    )
    parser.add_argument(
        "--output",
        default=None,
        metavar="FILE",
        dest="output_file",
        help="Write output to a file (format auto-detected from extension)",
    )
    parser.add_argument(
        "--format",
        choices=VALID_FORMATS,
        default=None,
        dest="out_format",
        help="Output format (default: text, or auto-detected from --output extension)",
    )
    parser.add_argument(
        "--style",
        choices=list(STYLE_MAP.keys()),
        default=None,
        help="Table style for text output (default: cycles through all styles)",
    )
    parser.add_argument(
        "--compose-style",
        nargs="+",
        choices=list(STYLE_MAP.keys()),
        default=None,
        dest="compose_styles",
        help="Layer multiple styles on top of each other (e.g. --compose-style rst double_border)",
    )
    parser.add_argument(
        "--sort-by",
        default=None,
        metavar="FIELD",
        help="Sort rows by the given field name",
    )
    parser.add_argument(
        "--fields",
        nargs="+",
        default=None,
        metavar="FIELD",
        help="Only display the specified fields",
    )
    parser.add_argument(
        "--no-header",
        action="store_true",
        default=False,
        help="Hide the header row",
    )
    parser.add_argument(
        "--align",
        choices=["l", "c", "r"],
        default=None,
        help="Alignment for all columns (l=left, c=center, r=right)",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        default=False,
        help="Run full demo showing all styles and themes",
    )
    return parser.parse_args(argv)


def _run_demo() -> None:
    """Run the full demo showing all styles and color themes."""
    table = PrettyTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)

    for style in TableStyle:
        print("PrettyTable style:", style.name)
        print()
        table.set_style(style)
        print(table)
        print()

    color_table = ColorTable()
    color_table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            color_table.add_row(row, divider=True)
        else:
            color_table.add_row(row)

    for name, theme in vars(Themes).items():
        if isinstance(theme, Theme):
            print("ColorTable theme:", name)
            print()
            color_table.theme = theme
            print(color_table)
            print()


def main(argv: list[str] | None = None) -> None:
    """Entry point for the prettytable CLI."""
    args = _parse_args(argv)

    if args.demo:
        _run_demo()
        return

    # Load table from input file or use built-in demo data
    if args.input_file:
        table = _load_table_from_file(args.input_file)
        # Apply display options to loaded table
        if args.style is not None:
            table.set_style(args.style)
        if args.compose_styles is not None:
            for i, s in enumerate(args.compose_styles):
                table.set_style(s, compose=(i > 0))
        if args.sort_by is not None:
            table.sortby = args.sort_by
        if args.fields is not None:
            table.fields = args.fields
        if args.no_header:
            table.header = False
        if args.align is not None:
            table.align = args.align
    else:
        table = _build_table(
            FIELD_NAMES,
            ROWS,
            sort_by=args.sort_by,
            fields=args.fields,
            no_header=args.no_header,
            style=args.style,
            compose_styles=args.compose_styles,
            align=args.align,
        )

    # Determine output format
    out_format = args.out_format
    if out_format is None:
        if args.output_file:
            out_format = _detect_output_format(args.output_file)
        else:
            out_format = "text"

    output = table.get_formatted_string(out_format)

    # Write to file or stdout
    if args.output_file:
        Path(args.output_file).write_text(output, encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
