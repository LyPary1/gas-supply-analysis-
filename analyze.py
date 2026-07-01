"""
Анализ показателей газовой отрасли РФ (2008–2019): доля ПНГ и внутренние
поставки газа. Учебный pet-проект: демонстрирует работу с pandas
(скользящая средняя, поиск точек перелома тренда) и построение графика.

Запуск:
    python analyze.py
"""

import pandas as pd
import matplotlib.pyplot as plt

DATA_PATH = "data/gas_supply.csv"
WINDOW = 3  # окно скользящей средней (лет)


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.sort_values("year").reset_index(drop=True)
    return df


def add_moving_average(df: pd.DataFrame, column: str, window: int) -> pd.DataFrame:
    df[f"{column}_ma{window}"] = df[column].rolling(window=window, min_periods=1).mean()
    return df


def find_turning_points(df: pd.DataFrame, column: str) -> list[dict]:
    """Находит годы, где тренд менялся с роста на падение или наоборот."""
    diffs = df[column].diff()
    turning_points = []
    for i in range(2, len(diffs)):
        prev_sign = diffs.iloc[i - 1] > 0
        curr_sign = diffs.iloc[i] > 0
        if prev_sign != curr_sign and not pd.isna(diffs.iloc[i - 1]):
            turning_points.append({
                "year": int(df["year"].iloc[i]),
                "value": df[column].iloc[i],
            })
    return turning_points


def plot(df: pd.DataFrame, out_path: str = "chart.png") -> None:
    fig, ax1 = plt.subplots(figsize=(9, 5))

    ax1.plot(df["year"], df["png_share_percent"], marker="o", color="#1F4E79", label="Доля ПНГ, %")
    ax1.plot(df["year"], df["png_share_percent_ma3"], linestyle="--", color="#1F4E79",
              alpha=0.5, label=f"Скользящая средняя ({WINDOW} года)")
    ax1.set_xlabel("Год")
    ax1.set_ylabel("Доля ПНГ, %", color="#1F4E79")

    ax2 = ax1.twinx()
    ax2.plot(df["year"], df["domestic_supply_bcm"], marker="s", color="#B22222", label="Поставки газа, млрд м³")
    ax2.set_ylabel("Внутренние поставки газа, млрд м³", color="#B22222")

    fig.suptitle("Динамика доли ПНГ и внутренних поставок газа, 2008–2019")
    fig.legend(loc="lower right", bbox_to_anchor=(0.9, 0.12))
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    print(f"График сохранён: {out_path}")


def main():
    df = load_data(DATA_PATH)
    df = add_moving_average(df, "png_share_percent", WINDOW)

    print("Исходные данные:")
    print(df.to_string(index=False))

    turning_points = find_turning_points(df, "png_share_percent")
    print("\nЗначимые точки перелома тренда (доля ПНГ):")
    if turning_points:
        for tp in turning_points:
            print(f"  {tp['year']}: {tp['value']}%")
    else:
        print("  выраженных переломов тренда не найдено — рост монотонный")

    plot(df)


if __name__ == "__main__":
    main()
