
import csv
import json
from pathlib import Path
from statistics import mean

from mcp.server.fastmcp import FastMCP


# Create MCP server
mcp = FastMCP("Data Analysis MCP")

# Folder containing datasets
DATA_DIR = Path("backend/data_analysis").resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".csv", ".xlsx"}
MAX_FILE_SIZE = 10 * 1024 * 1024


def load_dataset(filename: str):
    """Load a CSV or Excel dataset safely."""

    # Prevent access outside the dataset folder
    file_path = (DATA_DIR / filename).resolve()

    if not file_path.is_relative_to(DATA_DIR):
        raise ValueError("Invalid file path")

    if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError("Only CSV and XLSX files are supported")

    if not file_path.is_file():
        raise FileNotFoundError("Dataset not found")

    if file_path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("Dataset exceeds 10 MB limit")

    if file_path.suffix.lower() == ".csv":
        with file_path.open(
            "r", encoding="utf-8-sig", newline=""
        ) as file:
            reader = csv.DictReader(file)
            rows = list(reader)
            columns = reader.fieldnames or []

    else:
        from openpyxl import load_workbook

        workbook = load_workbook(
            file_path, read_only=True, data_only=True
        )
        try:
            sheet = workbook.active
            values = sheet.iter_rows(values_only=True)
            headers = next(values, None)

            if headers is None:
                return [], []

            columns = [str(value or "") for value in headers]
            rows = [
                dict(zip(columns, row))
                for row in values
            ]
        finally:
            workbook.close()

    return columns, rows


@mcp.tool()
def dataset_summary(filename: str) -> str:
    """Return dataset columns, row count and missing values."""

    columns, rows = load_dataset(filename)

    missing_values = {
        column: sum(
            1 for row in rows
            if row.get(column) is None
            or str(row.get(column)).strip() == ""
        )
        for column in columns
    }

    result = {
        "filename": filename,
        "total_rows": len(rows),
        "total_columns": len(columns),
        "columns": columns,
        "missing_values": missing_values,
    }

    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def numeric_statistics(filename: str, column: str) -> str:
    """Calculate count, sum, average, minimum and maximum."""

    columns, rows = load_dataset(filename)

    if column not in columns:
        raise ValueError(f"Column '{column}' not found")

    numbers = []

    for row in rows:
        value = row.get(column)

        if value is None or str(value).strip() == "":
            continue

        try:
            numbers.append(float(value))
        except (ValueError, TypeError):
            continue

    if not numbers:
        raise ValueError("No numeric values found in column")

    result = {
        "filename": filename,
        "column": column,
        "count": len(numbers),
        "sum": sum(numbers),
        "average": mean(numbers),
        "minimum": min(numbers),
        "maximum": max(numbers),
    }

    return json.dumps(result, ensure_ascii=False)


if __name__ == "__main__":
    mcp.run(transport="stdio")
