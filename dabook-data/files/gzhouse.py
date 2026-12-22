"""广州住房交易记录 | 《数据分析：从问题到证据》配套实验 v1
默认只生成模拟记录。持有使用许可和指定快照时可传 --source gzhouse.csv。
依赖 Python 3.10+、pandas、numpy、matplotlib。所有统计仅输出汇总。
"""
# %% imports
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

SHA256 = "b20fdace75f3cfee6c9c9b0a8a1ca1b9924894a035cdc3734c32e455dfea4ec6"
REAL_NAMES = ["科学城", "棠下", "广钢新城", "滨江东"]
DEMO_NAMES = ["甲区", "乙区", "丙区", "丁区"]
HOUSING = "数字室厅格式"


# %% simulate
def simulate():
    """独立构造的虚拟记录。不抽取原表，不拟合真实价格。"""
    rng = np.random.default_rng(915)
    rows = []
    # 戊区在 2024 年首次出现，便于观察没匹配到历史值的记录。
    for year in (2023, 2024):
        for j, board in enumerate(DEMO_NAMES + (["戊区"] if year == 2024 else [])):
            for i in range(100):
                area = int(rng.integers(45, 126))
                price = (30000, 26500, 38000, 43000, 18000)[j]
                if j == 1 and i < 25:
                    price += 22000  # 乙区有一小组高单价记录
                price += int(rng.integers(-3500, 3501))
                rows.append([board, f"{year}-06-{i % 28 + 1:02d}", HOUSING,
                             area, area * price / 10000, price])
    rows.extend([rows[0].copy(), rows[-1].copy(),
                 ["甲区", "2024-10-09", "车位", None, 18, 15000],
                 ["甲区", "2024-11-01", "其他或未知", 18, 60, 33333],
                 ["乙区", "2024-06-01", HOUSING, None, 99, 29000]])
    df = pd.DataFrame(rows, columns=["board_name", "deal_date", "object_type",
                                    "area_sqm", "deal_total_wan", "deal_unit_yuan"])
    df.insert(0, "source_row", range(1, len(df) + 1))
    return df


def load_records(source=None):
    if source is None:
        return simulate(), DEMO_NAMES
    path = Path(source)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("文件与课堂指定的 v01 不一致。请核对版本，勿将其他文件改名代用。")
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    assert df.shape == (70300, 26)
    return df, REAL_NAMES


# %% measure
def measure(df):
    """第 9 章。平台单价作主指标，重算值只用于核验。"""
    t = df.loc[df.object_type.eq(HOUSING)].copy()
    ok = (t.area_sqm.gt(0) & t.deal_total_wan.gt(0) & t.deal_unit_yuan.gt(0))
    t = t.loc[ok].copy()
    calc = t.deal_total_wan * 10000 / t.area_sqm
    delta = (calc - t.deal_unit_yuan).abs()
    audit = dict(n=len(df), cols=df.shape[1],
                 parking=int(df.object_type.eq("车位").sum()),
                 other=int((~df.object_type.isin([HOUSING, "车位"])).sum()),
                 missing_area=int(df.area_sqm.isna().sum()),
                 numeric=len(ok), invalid=int((~ok).sum()),
                 diff1=int((delta > 1).sum()),
                 diff_pct=int((delta / t.deal_unit_yuan > .01).sum()))
    return t, audit


# %% clean
def clean(df, eligible, audit):
    """第 11 章。只排除行号，其余内容同时相同才记一次。"""
    assert df.source_row.notna().all() and df.source_row.is_unique
    cols = df.columns.drop("source_row").tolist()
    repeat = eligible.duplicated(subset=cols, keep="first")
    base = eligible.loc[~repeat].copy()
    base["year"] = pd.to_datetime(base.deal_date, errors="raise").dt.year
    audit.update(duplicates_all=int(df.duplicated(subset=cols).sum()),
                 duplicates=int(repeat.sum()), kept=len(base),
                 n_2024_before=int(eligible.deal_date.str.startswith("2024").sum()))
    assert len(base) == audit["numeric"] - audit["invalid"] - audit["duplicates"]
    return base


# %% join
def join_years(base, audit):
    """第 12 章。2023 年每个板块一行，用左连接保留 2024 年记录。"""
    previous = base.loc[base.year.eq(2023)]
    current = base.loc[base.year.eq(2024)]
    assert previous.board_name.notna().all() and current.board_name.notna().all()
    ref = previous.groupby("board_name", as_index=False).agg(
        median_2023=("deal_unit_yuan", "median"), n_2023=("source_row", "size"))
    assert ref.board_name.is_unique
    joined = current.merge(ref, on="board_name", how="left",
                           validate="many_to_one", indicator=True)
    assert len(joined) == len(current) and joined.source_row.is_unique
    unmatched = joined._merge.eq("left_only")
    audit.update(prev=len(previous), groups=len(ref), current=len(joined),
                 boards=int(current.board_name.nunique()),
                 unmatched=int(unmatched.sum()), matched=int((~unmatched).sum()),
                 absent_boards=int(joined.loc[unmatched, "board_name"].nunique()))
    return joined, ref


# %% describe
def describe(frame, names):
    """第 13 章。每条记录等权，四分位数使用线性插值。"""
    rows = []
    for board in names:
        part = frame.loc[frame.board_name.eq(board)]
        x = part.deal_unit_yuan
        q1, med, q3 = x.quantile([.25, .5, .75]).tolist()
        rows.append(dict(board=board, n=len(part), q1=q1, median=med, q3=q3,
                         mean=round(float(x.mean()), 2),
                         area=round(float(part.area_sqm.median()), 3)))
    return rows


def compare(joined, names):
    same_range = joined.loc[joined.area_sqm.between(60, 100)]
    return {"all": describe(joined, names), "mid": describe(same_range, names)}


# %% plot
def draw(rows):
    """区间表示中间一半记录的单价，圆点表示中位数，菱形表示均值。"""
    fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
    for i, r in enumerate(rows):
        ax.plot([r["q1"], r["q3"]], [i, i], color="#9ac5f9", lw=10,
                solid_capstyle="butt", label="Q1 to Q3" if not i else None)
        ax.scatter(r["median"], i, s=64, c="#004fce", zorder=3,
                   label="Median" if not i else None)
        ax.scatter(r["mean"], i, s=52, c="#b7480b", marker="D", zorder=4,
                   label="Mean" if not i else None)
    # A—D 与输出表行序对应，避免本机缺少中文字体。
    ax.set_yticks(range(len(rows)), labels=list("ABCD"))
    ax.set_ylim(len(rows) - .5, -.5)
    ax.set_xlabel("CNY per square metre, 2024")
    ax.grid(axis="x", alpha=.18)
    ax.spines[["right", "top", "left"]].set_visible(False)
    ax.legend(ncols=3, frameon=False, loc="lower center", bbox_to_anchor=(.5, 1))
    return fig


# %% cli
def run(source=None):
    df, names = load_records(source)
    eligible, audit = measure(df)
    base = clean(df, eligible, audit)
    joined, _ = join_years(base, audit)
    return dict(mode="gzhouse-v01" if source else "simulation", audit=audit,
                results=compare(joined, names))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="有权使用的 v01 结构化 CSV")
    parser.add_argument("--json", type=Path, help="保存汇总结果")
    parser.add_argument("--plot", type=Path, help="保存全部面积的区间图")
    args = parser.parse_args()
    report = run(args.source)
    print("广州平台记录 v01" if args.source else "模拟数据 · 虚拟片区")
    print(report["audit"])
    for key, title in [("all", "全部面积"), ("mid", "60–100 平方米")]:
        print(title)
        print(pd.DataFrame(report["results"][key], index=list("ABCD")))
    if args.json:
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.plot:
        draw(report["results"]["all"]).savefig(args.plot, dpi=160)
