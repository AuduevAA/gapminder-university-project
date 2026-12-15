"""Чтение набора Gapminder из CSV без pandas."""

import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV_PATH = PROJECT_ROOT / "data" / "source.csv"


def load_data(file_path=DEFAULT_CSV_PATH):
    """Возвращает список словарей, прочитанных из CSV.

    Числовые поля сразу преобразуются к int/float, чтобы их можно было
    использовать в вычислениях без повторного преобразования.
    """
    rows = []
    with open(file_path, mode="r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required_columns = {"country", "continent", "year", "lifeExp", "pop", "gdpPercap"}
        if reader.fieldnames is None or not required_columns.issubset(reader.fieldnames):
            raise ValueError(
                "В CSV не найдены обязательные столбцы: "
                + ", ".join(sorted(required_columns))
            )

        for line_number, row in enumerate(reader, start=2):
            try:
                rows.append({
                    "country": row["country"].strip(),
                    "continent": row["continent"].strip(),
                    "year": int(row["year"]),
                    "lifeExp": float(row["lifeExp"]),
                    "pop": int(row["pop"]),
                    "gdpPercap": float(row["gdpPercap"]),
                })
            except (TypeError, ValueError) as error:
                raise ValueError(f"Ошибка в строке CSV №{line_number}: {error}") from error

    if not rows:
        raise ValueError("CSV-файл не содержит строк с данными.")
    return rows


if __name__ == "__main__":
    data = load_data()
    print(f"Успешно прочитано строк: {len(data)}")
    print("Первая запись:", data[0])
