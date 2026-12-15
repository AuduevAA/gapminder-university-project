"""Анализ данных Gapminder с помощью Python, NumPy и Matplotlib."""

from collections import defaultdict
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np

# Позволяет запускать файл и как `python src/analysis.py`, и из IDE.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from load_data import load_data  # noqa: E402

RESULTS_DIR = PROJECT_ROOT / "results"
CHARTS_DIR = PROJECT_ROOT / "charts"
FINAL_YEAR = 2007


def average(values):
    """Возвращает среднее арифметическое списка чисел."""
    if not values:
        return 0.0
    return sum(values) / len(values)


def sum_values(rows, field):
    """Суммирует значения выбранного числового поля."""
    return sum(row[field] for row in rows)


def group_sum(rows, category_field, value_function, year=None):
    """Суммирует вычисляемое значение по категориям.

    Если передан year, в расчёт входят только записи за этот год.
    """
    totals = defaultdict(float)
    for row in rows:
        if year is None or row["year"] == year:
            totals[row[category_field]] += value_function(row)
    return dict(totals)


def group_average(rows, category_field, value_field, year=None):
    """Считает среднее значение поля по категориям."""
    grouped_values = defaultdict(list)
    for row in rows:
        if year is None or row["year"] == year:
            grouped_values[row[category_field]].append(row[value_field])
    return {key: average(values) for key, values in grouped_values.items()}


def year_average(rows, value_field):
    """Считает среднее выбранного показателя для каждого года."""
    return group_average(rows, "year", value_field)


def estimated_gdp(row):
    """Оценка общего ВВП страны за год: население × ВВП на душу населения."""
    return row["pop"] * row["gdpPercap"]


def format_number(value, decimals=2):
    """Форматирует число с пробелами между тысячами и десятичной запятой."""
    return f"{value:,.{decimals}f}".replace(",", " ").replace(".", ",")


def run_numpy_block(rows):
    """Показывает базовые операции NumPy на данных исходного CSV."""
    life_values = np.array([row["lifeExp"] for row in rows], dtype=float)
    print("\n=== NumPy ===")
    print("Форма массива lifeExp:", life_values.shape)
    print("Средняя продолжительность жизни:", round(float(life_values.mean()), 2))
    print("Максимальная продолжительность жизни:", round(float(life_values.max()), 2))

    above_average = life_values[life_values > life_values.mean()]
    print("Количество значений lifeExp выше среднего:", len(above_average))

    numeric_table = np.array(
        [[row["pop"], row["gdpPercap"]] for row in rows],
        dtype=float,
    )
    print("Форма таблицы [pop, gdpPercap]:", numeric_table.shape)
    print("Первые три строки и два столбца:")
    print(numeric_table[:3, :2])

    derived_values = np.array([estimated_gdp(row) for row in rows], dtype=float)
    print("Среднее значение estimated_gdp по всем строкам:", format_number(float(derived_values.mean())))


def create_charts(rows):
    """Создаёт и сохраняет четыре обязательных графика."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams["figure.figsize"] = (10, 6)
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.grid"] = True
    plt.rcParams["grid.alpha"] = 0.25

    # 1. Линия: средняя ожидаемая продолжительность жизни по годам.
    by_year = year_average(rows, "lifeExp")
    years = sorted(by_year)
    fig, ax = plt.subplots()
    ax.plot(years, [by_year[year] for year in years], marker="o", linewidth=2)
    ax.set_title("Средняя продолжительность жизни по годам")
    ax.set_xlabel("Год")
    ax.set_ylabel("Ожидаемая продолжительность жизни, лет")
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "life_expectancy_by_year.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 2. Столбцы: сумма оценочного ВВП по континентам за 2007 год.
    continent_gdp = group_sum(rows, "continent", estimated_gdp, year=FINAL_YEAR)
    categories = sorted(continent_gdp)
    continent_names_ru = {
        "Africa": "Африка",
        "Americas": "Америка",
        "Asia": "Азия",
        "Europe": "Европа",
        "Oceania": "Океания",
    }
    category_labels = [continent_names_ru.get(category, category) for category in categories]
    values = [continent_gdp[category] / 1_000_000_000_000 for category in categories]
    fig, ax = plt.subplots()
    ax.bar(category_labels, values)
    ax.set_title(f"Оценочный общий ВВП по континентам ({FINAL_YEAR})")
    ax.set_xlabel("Континент")
    ax.set_ylabel("Оценочный ВВП, трлн междунар. долл. (PPP, 2005)")
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "estimated_gdp_by_continent_2007.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 3. Гистограмма: распределение ВВП на душу населения по всем записям.
    gdp_per_capita = [row["gdpPercap"] for row in rows]
    fig, ax = plt.subplots()
    ax.hist(gdp_per_capita, bins=30, edgecolor="black")
    ax.set_title("Распределение ВВП на душу населения")
    ax.set_xlabel("ВВП на душу населения, междунар. долл. (PPP, 2005)")
    ax.set_ylabel("Количество наблюдений")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "gdp_per_capita_distribution.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 4. Scatter: ВВП на душу населения и продолжительность жизни за 2007 год.
    latest_rows = [row for row in rows if row["year"] == FINAL_YEAR]
    fig, ax = plt.subplots()
    ax.scatter(
        [row["gdpPercap"] for row in latest_rows],
        [row["lifeExp"] for row in latest_rows],
        alpha=0.75,
    )
    ax.set_title(f"ВВП на душу населения и продолжительность жизни ({FINAL_YEAR})")
    ax.set_xlabel("ВВП на душу населения, междунар. долл. (PPP, 2005)")
    ax.set_ylabel("Ожидаемая продолжительность жизни, лет")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "gdp_vs_life_expectancy_2007.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def write_answers(rows):
    """Вычисляет результаты и записывает их в results/answers.txt."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    life_values = [row["lifeExp"] for row in rows]
    overall_life_average = average(life_values)

    gdp_by_continent = group_sum(rows, "continent", estimated_gdp, year=FINAL_YEAR)
    leading_continent = max(gdp_by_continent, key=gdp_by_continent.get)
    continent_names_ru = {
        "Africa": "Африка",
        "Americas": "Америка",
        "Asia": "Азия",
        "Europe": "Европа",
        "Oceania": "Океания",
    }
    leading_continent_ru = continent_names_ru.get(leading_continent, leading_continent)

    life_by_year = year_average(rows, "lifeExp")
    best_year = max(life_by_year, key=life_by_year.get)

    life_by_continent = group_average(rows, "continent", "lifeExp", year=FINAL_YEAR)
    africa_life = life_by_continent.get("Africa", 0.0)
    europe_life = life_by_continent.get("Europe", 0.0)

    average_derived_gdp = average([estimated_gdp(row) for row in rows])
    country_count = len({row["country"] for row in rows})
    continent_count = len({row["continent"] for row in rows})
    latest_rows = [row for row in rows if row["year"] == FINAL_YEAR]
    population_total_2007 = sum_values(latest_rows, "pop")

    lines = [
        "ИТОГИ АНАЛИЗА НАБОРА GAPMINDER",
        "=" * 36,
        f"Строк с данными в CSV: {len(rows)}",
        f"Количество стран: {country_count}",
        f"Количество континентов: {continent_count}",
        f"Период наблюдений: {min(row['year'] for row in rows)}–{max(row['year'] for row in rows)} гг.",
        f"Суммарное население стран в наборе за {FINAL_YEAR} год: {format_number(population_total_2007, 0)} человек",
        f"Средняя ожидаемая продолжительность жизни по всем записям: {format_number(overall_life_average)} лет",
        f"Континент с наибольшим оценочным ВВП в {FINAL_YEAR} году: {leading_continent_ru}",
        f"Оценочный ВВП ({leading_continent_ru}) в {FINAL_YEAR} году: {format_number(gdp_by_continent[leading_continent] / 1_000_000_000_000)} трлн междунар. долл. (PPP, 2005)",
        f"Год с максимальной средней продолжительностью жизни в наборе: {best_year} ({format_number(life_by_year[best_year])} лет)",
        f"Сравнение в {FINAL_YEAR} году — средняя продолжительность жизни в Африке: {format_number(africa_life)} лет",
        f"Сравнение в {FINAL_YEAR} году — средняя продолжительность жизни в Европе: {format_number(europe_life)} лет",
        f"Разница Европа − Африка в {FINAL_YEAR} году: {format_number(europe_life - africa_life)} лет",
        f"Среднее значение estimated_gdp на одну запись (страна-год): {format_number(average_derived_gdp)} междунар. долл. (PPP, 2005)",
        "",
        "Средняя ожидаемая продолжительность жизни по годам:",
    ]
    for year in sorted(life_by_year):
        lines.append(f"  {year}: {format_number(life_by_year[year])} лет")
    lines.extend([
        "",
        "Примечание: оценочный общий ВВП рассчитан как население × ВВП на душу населения.",
        "Это оценка на основе показателя gdpPercap, а не отдельный исходный столбец CSV. Денежные значения gdpPercap выражены в международных долларах с поправкой на паритет покупательной способности (PPP), в ценах 2005 года.",
    ])

    output_path = RESULTS_DIR / "answers.txt"
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n" + "\n".join(lines))
    print(f"\nРезультаты записаны: {output_path.relative_to(PROJECT_ROOT)}")
    return {
        "overall_life_average": overall_life_average,
        "gdp_by_continent": gdp_by_continent,
        "life_by_year": life_by_year,
        "life_by_continent": life_by_continent,
        "average_derived_gdp": average_derived_gdp,
    }


def main():
    rows = load_data()
    print(f"Загружено записей: {len(rows)}")
    write_answers(rows)
    run_numpy_block(rows)
    create_charts(rows)
    print(f"\nГрафики сохранены в папке: {CHARTS_DIR.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
