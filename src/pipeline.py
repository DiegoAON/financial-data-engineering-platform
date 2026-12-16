import random
import time

# Generación de datos originales
from data_generation.generate_transactions import (
    TOTAL_TRANSACTIONS,
    OUTPUT_PATH as ORIGINAL_PATH,
    generate_dataset,
    save_to_csv,
)

# Generación de datos sucios
from data_generation.create_dirty_dataset import (
    OUTPUT_PATH as DIRTY_PATH,
    load_transactions as load_original,
    introduce_errors,
    save_transactions,
)

# Limpieza
from cleaning.clean_transactions import (
    CLEAN_PATH,
    REJECTED_PATH,
    load_transactions as load_dirty,
    clean_transactions,
    save_csv,
)

# Reporte de calidad
from quality.data_quality_report import (
    REPORT_PATH,
    build_report,
)

SEED = 42
TOTAL_STEPS = 4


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
    save_csv(clean_rows, CLEAN_PATH, fieldnames)
    save_csv(rejected_rows, REJECTED_PATH, fieldnames + ["errors"])

    print(f"Limpias: {len(clean_rows)} | Rechazadas: {len(rejected_rows)}")
    return clean_rows, rejected_rows


def step_report(clean_rows, rejected_rows):
    report = build_report(clean_rows, rejected_rows)
    print(report)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        file.write(report)
    print(f"\nReporte guardado en {REPORT_PATH}")


def main():
    started = time.time()

    print("=" * 50)
    print("PIPELINE DE TRANSACCIONES FINANCIERAS")
    print("=" * 50)

    run_step(1, "Generar transacciones", step_generate)
    run_step(2, "Introducir errores (dataset sucio)", step_dirty)
    clean_rows, rejected_rows = run_step(3, "Validar y limpiar", step_clean)
    run_step(4, "Reporte de calidad de datos", step_report, clean_rows, rejected_rows)

    print("\n" + "=" * 50)
    print(f"Pipeline completado en {time.time() - started:.1f} s")
    print("=" * 50)


if __name__ == "__main__":
    main()
