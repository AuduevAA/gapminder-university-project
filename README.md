# Анализ социально-экономических показателей стран (Gapminder)

## Автор

**ФИО:** [Айдуев Абдулазим Арсланалиевич]  
**Группа:** [ФИ-1]

## Исследовательский вопрос

**Как различаются средняя ожидаемая продолжительность жизни и оценочный экономический масштаб континентов, и как эти показатели менялись в 1952–2007 годах?**

Временная динамика рассматривается по всем 12 годам наблюдений, а сравнение континентов по экономическому масштабу — за последний год набора, 2007-й.

## Данные

- Файл: `data/source.csv`.
- Набор: Gapminder — учебная выборка по 142 странам и 5 континентам.
- Размер: 1 704 строки наблюдений, 6 столбцов.
- Период: 1952–2007 годы, шаг 5 лет.
- Столбцы: `country`, `continent`, `year`, `lifeExp`, `pop`, `gdpPercap`.
- Лицензия пакета `gapminder` на CRAN — CC0; при использовании данных указываем Gapminder и пакет как источник: <https://cran.r-project.org/web/packages/gapminder/index.html>.
- Описание набора и единиц измерения: <https://stat.ethz.ch/CRAN/web/packages/gapminder/vignettes/gapminder.html>.
- Страница Gapminder с открытыми данными: <https://www.gapminder.org/data/>.
- CSV-зеркало с теми же наблюдениями: <https://raw.githubusercontent.com/plotly/datasets/master/gapminderDataFiveYear.csv>.

## Установка и запуск

Самый простой способ — дважды щёлкнуть `run_project.bat` в корне проекта. Он создаст виртуальное окружение, установит библиотеки и запустит анализ.

Либо откройте PowerShell в папке проекта и выполните:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\analysis.py
```

Если команда `py` не найдена, попробуйте `python` вместо `py`.