# Financial Data Engineering Platform

Pipeline de ingeniería de datos que recibe transacciones financieras sintéticas, las **valida, limpia, tipifica y almacena** en formato columnar, genera un **reporte de calidad de datos** y construye **tablas agregadas listas para análisis**. El diseño sigue una arquitectura por capas (**Raw, Clean y Analytics**) pensada para escalar a AWS (S3, Glue, Athena, Lambda) y a un dashboard en Power BI.

> **Nota:** todos los datos son **sintéticos**. No se utiliza información bancaria real ni datos personales.

---

## Tabla de contenido

- [Problema que resuelve](#problema-que-resuelve)
- [Arquitectura](#arquitectura)
- [Tecnologías](#tecnologías)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Modelo de datos](#modelo-de-datos)
- [Reglas de calidad de datos](#reglas-de-calidad-de-datos)
- [Capa Analytics](#capa-analytics)
- [Instalación y uso](#instalación-y-uso)
- [Pruebas](#pruebas)
- [Resultados](#resultados)
- [Decisiones de diseño](#decisiones-de-diseño)
- [Roadmap](#roadmap)
- [Autor](#autor)

---

## Problema que resuelve

Una empresa financiera procesa miles de transacciones al día, pero enfrenta estos problemas:

- Los datos llegan de distintos archivos.
- Existen registros duplicados.
- Hay transacciones con campos incompletos o con valores inválidos.
- Los reportes se generan manualmente.
- No hay un proceso automatizado para analizar las operaciones.

Este proyecto construye una plataforma que automatiza la validación, la limpieza, el reporte de calidad y la preparación de indicadores, y deja los datos listos para consultarse con SQL.

---

## Arquitectura

El proyecto usa una versión sencilla del enfoque **Medallion**, con tres capas:

| Capa | Contenido | Estado |
|---|---|---|
| **Raw** | Datos originales y datos con errores, sin modificar | Implementada |
| **Clean** | Datos validados, depurados y tipados | Implementada |
| **Analytics** | Tablas agregadas, preparadas para consultas y análisis | Implementada |

```mermaid
flowchart TD
    A[Generador de transacciones] --> B[("Raw: original<br/>transactions.csv")]
    B --> C[Generador de errores controlados]
    C --> D[("Raw: with_errors<br/>transactions_dirty.csv")]
    D --> E[Validación y limpieza]
    E --> F[("Clean: transactions<br/>transactions_clean.parquet")]
    E --> G[("Clean: rejected<br/>transactions_rejected.csv")]
    E --> H[("Clean: reports<br/>data_quality_report.txt")]
    F --> I[Agregación]
    I --> J[("Analytics<br/>4 tablas en Parquet")]
    J -.-> K[Amazon S3]
    K -.-> L[AWS Glue Data Catalog]
    L -.-> M[Amazon Athena]
    M -.-> N[Power BI / Dashboard]
    O[AWS Lambda] -.-> E

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef planned fill:#f3f4f6,stroke:#9ca3af,color:#374151,stroke-dasharray: 5 5
    class A,B,C,D,E,F,G,H,I,J done
    class K,L,M,N,O planned
```

Las líneas punteadas y los bloques grises son componentes **planeados** (ver [Roadmap](#roadmap)).

### Pasos del pipeline

| # | Capa | Paso | Salida |
|---|---|---|---|
| 1 | Raw | Generar transacciones | `data/raw/original/transactions.csv` |
| 2 | Raw | Introducir errores controlados | `data/raw/with_errors/transactions_dirty.csv` |
| 3 | Clean | Validar y limpiar | `data/clean/rejected/transactions_rejected.csv` |
| 4 | Clean | Guardar datos limpios en Parquet | `data/clean/transactions/transactions_clean.parquet` |
| 5 | Clean | Reporte de calidad de datos | `data/clean/reports/data_quality_report.txt` |
| 6 | Analytics | Construir tablas agregadas | `data/analytics/<tabla>/<tabla>.parquet` (4 tablas) |

Los pasos 5 y 6 leen los archivos que realmente se guardaron en disco, no los datos en memoria.

---

## Tecnologías

| Tecnología | Uso | Estado |
|---|---|---|
| **Python** | Lenguaje principal del ETL | En uso |
| **PyArrow / Parquet** | Almacenamiento columnar con esquema explícito | En uso |
| **pytest** | Pruebas unitarias y de integración | En uso |
| **Git y GitHub** | Control de versiones y documentación | En uso |
| **AWS (S3, Glue, Athena, Lambda)** | Almacenamiento, catálogo, consultas SQL y automatización | Planeado |
| **PostgreSQL** | Exploración local y modelado relacional | Planeado |
| **Docker** | Reproducibilidad del entorno | Planeado |
| **Power BI** | Visualización y análisis financiero | Planeado |

---

## Estructura del proyecto

```
financial-data-engineering-platform/
├── data/
│   ├── raw/
│   │   ├── original/              # Datos originales generados
│   │   └── with_errors/           # Datos con errores inyectados
│   ├── clean/
│   │   ├── transactions/          # Datos válidos en Parquet
│   │   ├── rejected/              # Registros rechazados con su motivo
│   │   └── reports/               # Reporte de calidad de datos
│   └── analytics/
│       ├── daily_summary/
│       ├── category_summary/
│       ├── payment_method_summary/
│       └── merchant_summary/
├── docs/
├── sql/
├── src/
│   ├── config.py                  # Rutas centralizadas de todas las capas
│   ├── pipeline.py                # Orquestador de punta a punta
│   ├── data_generation/
│   │   ├── generate_transactions.py   # Genera el dataset base
│   │   └── create_dirty_dataset.py    # Inyecta errores controlados
│   ├── cleaning/
│   │   └── clean_transactions.py      # Validación, deduplicación y conversión de tipos
│   ├── quality/
│   │   └── data_quality_report.py     # Reporte de calidad de datos
│   ├── storage/
│   │   └── parquet_writer.py          # Escritura a Parquet con esquema explícito
│   └── analytics/
│       └── build_summaries.py         # Tablas agregadas de la capa Analytics
├── test/                          # Pruebas con pytest
├── pytest.ini
├── requirements.txt
├── README.md
└── LICENSE
```

Las carpetas dentro de `data/` se crean automáticamente al ejecutar el pipeline. La única que se versiona es `data/analytics/`, con un archivo `.gitkeep`, y su contenido generado está en el `.gitignore`.

---

## Modelo de datos

Cada transacción tiene los siguientes campos:

| Campo | Tipo (Parquet) | Descripción | Ejemplo |
|---|---|---|---|
| `transaction_id` | string | Identificador único | `TXN-000001` |
| `transaction_date` | date | Fecha de operación (`YYYY-MM-DD`) | `2026-05-06` |
| `customer_id` | string | Identificador ficticio del cliente | `CUST-058` |
| `transaction_type` | string | `payment`, `refund` o `transfer` | `payment` |
| `category` | string | `groceries`, `electronics`, `transport`, `entertainment`, `utilities` u `other` | `other` |
| `amount` | double | Importe en la moneda original | `583.32` |
| `currency` | string | `MXN` o `USD` | `MXN` |
| `payment_method` | string | `credit_card`, `debit_card`, `bank_transfer` o `cash` | `credit_card` |
| `transaction_status` | string | `completed`, `pending` o `rejected` | `completed` |
| `merchant_id` | string | Identificador del comercio | `MER-035` |
| `exchange_rate_to_mxn` | double | Tipo de cambio aplicado (1.0 para MXN) | `1.0` |
| `amount_mxn` | double | Importe convertido a pesos | `583.32` |

**Generación de datos:** 1,000 transacciones con semilla fija (`42`) para que los resultados sean reproducibles. Los importes se generan primero en pesos, según rangos realistas por categoría, y las transacciones en USD se convierten con un tipo de cambio fijo de 17.50.

**Errores inyectados:** 10 registros por cada tipo de error (50 en total), para poder verificar que el validador los detecta todos:

| Tipo de error | Registros |
|---|---|
| Campo obligatorio o categórico en blanco | 10 |
| Monto negativo | 10 |
| Moneda inválida | 10 |
| Estado inválido | 10 |
| Duplicado (mismo `transaction_id`) | 10 |

---

## Reglas de calidad de datos

Una fila se **rechaza** si incumple cualquiera de estas reglas:

| Regla | Detalle |
|---|---|
| Campos obligatorios | `transaction_id`, `transaction_date`, `customer_id` y `merchant_id` no pueden estar vacíos |
| Valores permitidos | `transaction_type`, `category`, `currency`, `payment_method` y `transaction_status` deben pertenecer a su catálogo |
| Monto válido | `amount` debe ser numérico, finito y mayor que 0 (se rechazan `nan` e `inf`) |
| Fecha válida | `transaction_date` debe cumplir el formato exacto `YYYY-MM-DD` y existir en el calendario |
| Unicidad | Si un `transaction_id` se repite, se conserva la primera aparición y se rechazan las siguientes |

Las filas rechazadas **no se descartan**: se guardan en `data/clean/rejected/transactions_rejected.csv` con una columna `errors` que explica el motivo.

---

## Capa Analytics

Se construyen cuatro tablas agregadas a partir de los datos limpios, cada una en su propia carpeta:

| Tabla | Agrupa por | Carpeta |
|---|---|---|
| `daily_summary` | Fecha | `data/analytics/daily_summary/` |
| `category_summary` | Categoría | `data/analytics/category_summary/` |
| `payment_method_summary` | Método de pago | `data/analytics/payment_method_summary/` |
| `merchant_summary` | Comercio | `data/analytics/merchant_summary/` |

Todas comparten las mismas columnas:

| Columna | Tipo | Descripción |
|---|---|---|
| (clave de agrupación) | date o string | Fecha, categoría, método de pago o comercio |
| `transaction_count` | int64 | Número de transacciones, en cualquier estado |
| `completed_count` | int64 | Número de transacciones con estado `completed` |
| `completed_amount_mxn` | double | Suma de `amount_mxn` de las transacciones completadas |
| `avg_completed_amount_mxn` | double | Promedio de las completadas (nulo si no hay ninguna) |

**Reglas de negocio de esta capa:**

- Solo las transacciones `completed` suman dinero. Las `pending` y `rejected` cuentan en `transaction_count`, pero no en los montos.
- Todos los montos están en pesos (`amount_mxn`), de modo que MXN y USD son comparables.
- Los reembolsos (`refund`) no se restan: se suman igual que un pago. Un cálculo neto queda como mejora pendiente.
- Las tablas por categoría, método de pago y comercio se ordenan de mayor a menor monto; la diaria, por fecha.

---

## Instalación y uso

### Requisitos

- Python 3.13 o superior (probado en 3.13 y 3.14)
- Git

### Instalación

```bash
git clone https://github.com/DiegoAON/financial-data-engineering-platform.git
cd financial-data-engineering-platform

python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### Ejecutar el pipeline completo

```bash
python src/pipeline.py
```

El pipeline genera los datos, los ensucia de forma controlada, los limpia, guarda el Parquet, escribe el reporte y construye las tablas de Analytics. Tarda menos de un segundo.

### Ejecutar un paso por separado

Los scripts importan las rutas desde `src/config.py`, así que se ejecutan como módulos desde la carpeta `src`:

```bash
cd src
python -m data_generation.generate_transactions
python -m data_generation.create_dirty_dataset
python -m cleaning.clean_transactions
python -m quality.data_quality_report
```

La capa Analytics se ejecuta desde el pipeline (paso 6).

### Archivos generados

| Capa | Archivo | Descripción |
|---|---|---|
| Raw | `data/raw/original/transactions.csv` | Dataset base (1,000 filas) |
| Raw | `data/raw/with_errors/transactions_dirty.csv` | Dataset con errores inyectados (1,050 filas) |
| Clean | `data/clean/transactions/transactions_clean.parquet` | Filas válidas con tipos |
| Clean | `data/clean/rejected/transactions_rejected.csv` | Filas rechazadas con su motivo |
| Clean | `data/clean/reports/data_quality_report.txt` | Reporte de calidad de datos |
| Analytics | `data/analytics/daily_summary/daily_summary.parquet` | Resumen por día |
| Analytics | `data/analytics/category_summary/category_summary.parquet` | Resumen por categoría |
| Analytics | `data/analytics/payment_method_summary/payment_method_summary.parquet` | Resumen por método de pago |
| Analytics | `data/analytics/merchant_summary/merchant_summary.parquet` | Resumen por comercio |

---

## Pruebas

```bash
pytest -v
```

La suite incluye **38 pruebas** que cubren:

- Validación de montos, fechas, catálogos y campos obligatorios.
- Detección de duplicados.
- Inyección de errores (cantidad esperada, sin modificar la entrada, error con pocas filas).
- **Prueba de integración:** el limpiador detecta todos los errores que inyecta el generador.
- Escritura de Parquet (esquema, ida y vuelta de valores y archivo vacío).
- Capa Analytics: solo las transacciones completadas suman dinero, cada transacción se cuenta una sola vez en cada tabla, todas las tablas suman el mismo monto total, y el esquema se conserva al guardar.

---

## Resultados

Ejecución del pipeline con la semilla por defecto.

**Calidad de datos:**

```
Total de registros procesados: 1050
Registros aceptados:           1000
Registros rechazados:          50

Porcentaje de aceptación:      95.24%
Porcentaje de rechazo:         4.76%
```

**Errores por categoría:**

| Error | Cantidad |
|---|---|
| `amount debe ser mayor que 0` | 10 |
| `Invalid currency` | 10 |
| `Invalid transaction status` | 10 |
| `Duplicate transaction_id` | 10 |
| `Missing required field: customer_id` | 2 |
| `Missing required field: merchant_id` | 2 |
| `Missing required field: transaction_date` | 2 |
| `Invalid category` | 2 |
| `amount no es un número` | 1 |
| `Invalid payment method` | 1 |

**Estado general de la calidad: Buena** (umbrales: 98% o más, excelente; 95% o más, buena; 90% o más, regular).

**Tablas de Analytics generadas:**

| Tabla | Filas |
|---|---|
| `daily_summary` | 329 |
| `category_summary` | 6 |
| `payment_method_summary` | 4 |
| `merchant_summary` | 50 |

Esquema del archivo Parquet de transacciones limpias:

```
transaction_id: string
transaction_date: date32[day]
customer_id: string
transaction_type: string
category: string
amount: double
currency: string
payment_method: string
transaction_status: string
merchant_id: string
exchange_rate_to_mxn: double
amount_mxn: double
```

---

## Decisiones de diseño

- **Arquitectura por capas.** Raw conserva los datos tal como llegan, Clean contiene solo datos validados y Analytics contiene datos agregados. Cada etapa se guarda en disco, así que cada capa se puede inspeccionar y reprocesar por separado.
- **Raw no se modifica.** Toda transformación ocurre al pasar a Clean.
- **Una carpeta por conjunto de datos.** Dentro de cada capa, cada dataset vive en su propia carpeta. En S3, una tabla de Athena apunta a una carpeta y lee todos sus archivos, que deben compartir esquema y formato; mezclarlos duplicaría o rompería los resultados.
- **Parquet como salida oficial de Clean y Analytics.** Guarda los tipos, pesa menos que un CSV y es el formato que mejor funciona con Glue y Athena. Por eso no se guarda una copia limpia en CSV.
- **Esquemas de Parquet explícitos.** Los tipos no dependen de lo que contengan los datos, de modo que Glue y Athena siempre ven el mismo esquema, incluso con archivos vacíos.
- **Cada capa lee lo que la anterior guardó.** El reporte y las tablas de Analytics parten de los archivos en disco, así que también verifican que lo almacenado es correcto.
- **Rutas centralizadas.** `src/config.py` es el único lugar donde se definen las rutas de las capas, de modo que reorganizar carpetas no obliga a tocar cada script.
- **Rechazar, no corregir.** En datos financieros es más seguro rechazar un registro y revisarlo que adivinar su valor (por ejemplo, convertir `-450` en `450`).
- **Estado `rejected` frente a registro rechazado.** `rejected` es un estado de negocio válido de una transacción (el banco la rechazó). Un registro rechazado por calidad de datos es otra cosa y va a `data/clean/rejected/`.
- **Pipeline modular.** Cada etapa es una función importable y también un script ejecutable por separado, lo que facilita probarla y automatizarla.
- **Reproducibilidad.** La semilla fija produce siempre el mismo dataset y los mismos conteos.

---

## Roadmap

- [x] Generador de transacciones sintéticas
- [x] Generador de errores controlados
- [x] Validación, deduplicación y conversión de tipos
- [x] Reporte de calidad de datos
- [x] Almacenamiento en Parquet con esquema explícito
- [x] Pipeline orquestado de punta a punta
- [x] Pruebas con pytest
- [x] Organización por capas Raw, Clean y Analytics con rutas centralizadas
- [x] Capa Analytics (tablas agregadas por día, categoría, método de pago y comercio)
- [ ] Subida a Amazon S3 (una carpeta por capa)
- [ ] Catálogo con AWS Glue y consultas SQL en Amazon Athena
- [ ] Automatización con AWS Lambda
- [ ] Dashboard en Power BI
- [ ] Contenedor con Docker
- [ ] Pruebas automáticas con GitHub Actions
- [ ] Importes con tipo `decimal` en lugar de `float`
- [ ] Montos netos en Analytics (restar reembolsos)

---

## Autor

**Diego Alejandro Osteguin Noyola**
Estudiante de Ingeniería en Tecnologías de la Información, Universidad Politécnica de San Luis Potosí.

- GitHub: [@DiegoAON](https://github.com/DiegoAON)
- LinkedIn: [diego-osteguin-noyola](https://www.linkedin.com/in/diego-osteguin-noyola-2176a8347)

---

## Licencia

Consulta el archivo [LICENSE](LICENSE).