import random
import time

import pyarrow.parquet as pq

from config import (
    ORIGINAL_PATH,
    DIRTY_PATH,
    CLEAN_PARQUET_PATH,
    REJECTED_PATH,
    REPORT_PATH,
)

# Raw: datos originales
from data_generation.generate_transactions import (
    TOTAL_TRANSACTIONS,
    generate_dataset,
    save_to_csv,
)

# Raw: datos con errores
from data_generation.create_dirty_dataset import (
    load_transactions as load_original,
    introduce_errors,
    save_transactions,
)

# Clean: validación y limpieza
from cleaning.clean_transactions import (
    load_transactions as load_dirty,
    clean_transactions,
    save_csv,
)

# Clean: almacenamiento y reporte
from storage.parquet_writer import save_parquet
from quality.data_quality_report import (
    build_report,
    load_transactions as load_rejected,
)

# Analytics: tablas agregadas
from analytics.build_summaries import build_and_save_analytics

SEED = 42
TOTAL_STEPS = 6


def run_step(number, name, func, *args):
    """Ejecuta un paso, mide el tiempo y avisa cuál falló si hay error."""
    print(f"\n[{number}/{TOTAL_STEPS}] {name}")
    print("-" * 50)
    started = time.time()

    try:
        result = func(*args)
    except Exception:
        print(f"ERROR en el paso {number}: {name}")
        raise

    print(f"OK ({time.time() - started:.1f} s)")
    return result


def step_generate():
    random.seed(SEED)
    rows = generate_dataset(TOTAL_TRANSACTIONS)
    save_to_csv(rows, ORIGINAL_PATH)
    print(f"{len(rows)} transacciones guardadas en {ORIGINAL_PATH}")


def step_dirty():
    random.seed(SEED)
    original_rows = load_original(ORIGINAL_PATH)
    dirty_rows = introduce_errors(original_rows)
    save_transactions(dirty_rows, DIRTY_PATH)
    print(f"{len(dirty_rows)} transacciones (con errores) guardadas en {DIRTY_PATH}")


def step_clean():
    dirty_rows = load_dirty(DIRTY_PATH)
    clean_rows, rejected_rows = clean_transactions(dirty_rows)

    fieldnames = list(dirty_rows[0].keys())
    save_csv(rejected_rows, REJECTED_PATH, fieldnames + ["errors"])

    print(f"Limpias: {len(clean_rows)} | Rechazadas: {len(rejected_rows)}")
    print(f"Rechazadas guardadas en {REJECTED_PATH}")
    return clean_rows


def step_parquet(clean_rows):
    save_parquet(clean_rows, CLEAN_PARQUET_PATH)
    print(f"{len(clean_rows)} filas guardadas en {CLEAN_PARQUET_PATH}")


def step_report():
    # El reporte lee los archivos que realmente se guardaron
    clean_rows = pq.read_table(CLEAN_PARQUET_PATH).to_pylist()
    rejected_rows = load_rejected(REJECTED_PATH)

    report = build_report(clean_rows, rejected_rows)
    print(report)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        file.write(report)
    print(f"\nReporte guardado en {REPORT_PATH}")


def step_analytics():
    # Analytics se construye a partir de los datos limpios guardados en disco
    clean_rows = pq.read_table(CLEAN_PARQUET_PATH).to_pylist()
    results = build_and_save_analytics(clean_rows)

    for table_name, row_count in results.items():
        print(f"{table_name}: {row_count} filas")


def main():
    started = time.time()

    print("=" * 50)
    print("PIPELINE DE TRANSACCIONES FINANCIERAS")
    print("=" * 50)

    run_step(1, "Raw: generar transacciones", step_generate)
    run_step(2, "Raw: introducir errores (dataset sucio)", step_dirty)
    clean_rows = run_step(3, "Clean: validar y limpiar", step_clean)
    run_step(4, "Clean: guardar datos limpios en Parquet", step_parquet, clean_rows)
    run_step(5, "Clean: reporte de calidad de datos", step_report)
    run_step(6, "Analytics: tablas agregadas", step_analytics)

    print("\n" + "=" * 50)
    print(f"Pipeline completado en {time.time() - started:.1f} s")
    print("=" * 50)


if __name__ == "__main__":
    main()