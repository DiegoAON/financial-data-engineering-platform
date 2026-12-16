import csv
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

CLEAN_PATH = BASE_DIR / "data" / "processed" / "transactions_clean.csv"
REJECTED_PATH = BASE_DIR / "data" / "processed" / "transactions_rejected.csv"
REPORT_PATH = BASE_DIR / "data" / "processed" / "data_quality_report.txt"

# Umbrales de aceptación (%) para el estado general. Es una decisión de negocio.
QUALITY_LEVELS = [
    (98, "Excelente"),
    (95, "Buena"),
    (90, "Regular"),
]
DEFAULT_LEVEL = "Deficiente"


def load_transactions(path):
    with open(path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


def calculate_percentage(part, total):
    if total == 0:
        return 0.0
    return part * 100 / total


def count_errors(rejected_rows):
    """Cuenta cuántas veces aparece cada error en la columna 'errors'."""
    counter = Counter()
    for row in rejected_rows:
        for error in (row.get("errors") or "").split(";"):
            error = error.strip()
            if error:
                counter[error] += 1
    return counter


def quality_status(acceptance_pct):
    for threshold, label in QUALITY_LEVELS:
        if acceptance_pct >= threshold:
            return label
    return DEFAULT_LEVEL


def build_report(clean_rows, rejected_rows):
    accepted = len(clean_rows)
    rejected = len(rejected_rows)
    total = accepted + rejected

    acceptance_pct = calculate_percentage(accepted, total)
    rejection_pct = calculate_percentage(rejected, total)
    errors = count_errors(rejected_rows)

    lines = [
        "REPORTE DE CALIDAD DE DATOS",
        "=" * 40,
        f"Total de registros procesados: {total}",
        f"Registros aceptados:           {accepted}",
        f"Registros rechazados:          {rejected}",
        "",
        f"Porcentaje de aceptación:      {acceptance_pct:.2f}%",
        f"Porcentaje de rechazo:         {rejection_pct:.2f}%",
        "",
        "Errores por categoría:",
    ]

    if errors:
        for error, count in errors.most_common():
            lines.append(f"  - {error}: {count}")
    else:
        lines.append("  (sin errores)")

    lines += [
        "",
        f"Estado general de la calidad: {quality_status(acceptance_pct)}",
    ]

    return "\n".join(lines)


if __name__ == "__main__":
    clean_rows = load_transactions(CLEAN_PATH)
    rejected_rows = load_transactions(REJECTED_PATH)

    report = build_report(clean_rows, rejected_rows)
    print(report)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        file.write(report)
    print("\nReporte guardado en:", REPORT_PATH)