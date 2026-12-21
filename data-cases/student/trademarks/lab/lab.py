"""DGSS2026 R06 的构造数据脚手架，输出逐题 CSV。"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KEY = ["permno", "year"]
DATES = ["publication_dt", "registration_dt"]
MARK_FIELDS = [
    "serial_no", "registration_no", *DATES, "permno", "gvkey",
    "itu_publication", "tm_value_real",
]
PANEL_FIELDS = [*KEY, "book_assets_real", "coverage"]
CHECKPOINT = ["serial_no", *KEY, "itu_publication", "tm_value_real"]
STAGES = ("check", "q9", "q10", "q11", "all")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_inputs(directory):
    marks = pd.read_csv(directory / "trademarks.csv", dtype={"serial_no": "string"})
    panel = pd.read_csv(directory / "firm_year.csv", dtype={"coverage": "string"})
    require(marks.columns.tolist() == MARK_FIELDS, "商标输入的列名或顺序不符字典。")
    require(panel.columns.tolist() == PANEL_FIELDS, "证券年度输入的列名或顺序不符字典。")
    require(marks.serial_no.notna().all() and marks.serial_no.str.strip().ne("").all()
            and marks.serial_no.is_unique, "商标标识必须非空且唯一。")
    require(panel[KEY].notna().all().all() and not panel.duplicated(KEY).any(),
            "证券年度键必须非缺且唯一。")
    require(panel.permno.gt(0).all() and panel.year.between(1961, 2016).all()
            and panel[KEY].mod(1).eq(0).all().all(), "证券年度键的取值无效。")
    require(np.isfinite(panel.book_assets_real).all() and panel.book_assets_real.gt(0).all(),
            "构造资产须为正且非缺。")
    require(panel.coverage.isin(["complete", "unknown"]).all(), "覆盖状态无效。")
    require(marks.itu_publication.isin([0, 1]).all(), "商标类型须为 0 或 1。")
    key = marks.permno.dropna()
    require(key.gt(0).all() and key.mod(1).eq(0).all(), "非缺证券号须为正整数。")
    values = marks.tm_value_real.dropna()
    require(np.isfinite(values).all() and values.ge(0).all(), "商标金额格式无效。")
    dates = marks[DATES].apply(pd.to_datetime, format="%Y-%m-%d")
    return marks, panel, dates


def missingness(marks, panel):
    return pd.DataFrame([
        (name, col, int(frame[col].isna().sum()))
        for name, frame in [("trademarks", marks), ("firm_year", panel)]
        for col in frame
    ], columns=["input", "field", "missing_n"])


def q9(marks, panel, dates):
    # 按要求标记第一个未通过的条件。公司号不作为附加筛选。
    audit = marks[["serial_no", "permno", "gvkey"]].copy()
    audit["event_dt"] = dates.min(axis=1)
    audit["year"] = audit.event_dt.dt.year.astype("Int64")
    reason = pd.Series("eligible", index=marks.index)
    stages = [("input", len(marks))]
    for name, failed in [
        ("missing_date", audit.event_dt.isna()),
        ("outside_period", ~audit.year.between(1961, 2016).fillna(False)),
        ("not_registered", ~marks.registration_no.fillna(0).gt(0)),
        ("missing_permno", marks.permno.isna()),
        ("missing_value", marks.tm_value_real.isna()),
    ]:
        reason.loc[reason.eq("eligible") & failed] = name
        stages.append((name, int(reason.eq("eligible").sum())))
    candidates = marks.loc[reason.eq("eligible"), CHECKPOINT[:2] + CHECKPOINT[3:]].copy()
    candidates["year"] = audit.loc[candidates.index, "year"]
    joined = candidates.merge(panel[KEY], on=KEY, how="left", validate="many_to_one", indicator=True)
    match = joined.loc[joined._merge.eq("both"), CHECKPOINT].sort_values("serial_no")
    reason.loc[reason.eq("eligible")] = "unmatched_panel"
    reason.loc[audit.serial_no.isin(match.serial_no)] = "matched"
    audit["reason"] = reason
    stages.append(("matched", len(match)))
    return audit.sort_values("serial_no"), pd.DataFrame(stages, columns=["step", "remaining"]), match


def q10(matched, panel):
    # 同一键可有多项商标，先聚合再保留完整的证券年度骨架。
    value = matched.tm_value_real.astype("float64")
    sums = matched.assign(
        inc=value.where(matched.itu_publication.eq(0), 0.0),
        itu=value.where(matched.itu_publication.eq(1), 0.0),
        tm_value_real=value,
    ).groupby(KEY).agg(
        count_valued=("serial_no", "size"),
        tm_value_sum_real=("tm_value_real", "sum"),
        tm_value_inc_real=("inc", "sum"),
        tm_value_itu_real=("itu", "sum"),
    )
    require(sums.index.isin(pd.MultiIndex.from_frame(panel[KEY])).all(),
            "交接表有面板外证券年度键。")
    result = panel.join(sums, on=KEY, validate="one_to_one")
    complete = result.coverage.eq("complete")
    unknown_subtotal = float(result.loc[~complete, "tm_value_sum_real"].sum())
    cols = sums.columns.tolist()
    result.loc[complete, cols] = result.loc[complete, cols].fillna(0)
    result.loc[~complete, cols] = np.nan
    result.loc[result.year.lt(1989), "tm_value_itu_real"] = np.nan
    for value_col, percent_col in [
        ("tm_value_sum_real", "output_pct"),
        ("tm_value_inc_real", "inc_pct"),
        ("tm_value_itu_real", "itu_pct"),
    ]:
        result[percent_col] = 100 * result[value_col] / result.book_assets_real
    total = float(matched.tm_value_real.sum())
    known = float(result.loc[complete, "tm_value_sum_real"].sum())
    require(abs(total - known - unknown_subtotal) <= 1e-9,
            "商标金额与已知和未知两组的已观察金额合计不符。")
    checks = pd.DataFrame([
        ("panel_keys", len(result)),
        ("coverage_complete", int(complete.sum())),
        ("coverage_unknown", int((~complete).sum())),
        ("positive_keys", int(result.tm_value_sum_real.gt(0).sum())),
        ("zero_keys", int(result.tm_value_sum_real.eq(0).sum())),
        ("matched_value", total),
        ("complete_value", known),
        ("unknown_observed_subtotal", unknown_subtotal),
        ("complete_money_equals_matched", int(abs(total-known) <= 1e-9)),
    ], columns=["check", "value"])
    result["count_valued"] = result.count_valued.astype("Int64")
    return result.sort_values(KEY), checks


def q11(matched, result):
    known = result.loc[result.coverage.eq("complete")]
    rows = []
    for label, part in [("complete_all", known),
                        ("complete_positive", known.loc[known.tm_value_sum_real.gt(0)])]:
        amount = part.tm_value_sum_real
        rate = part.output_pct
        rows.append((label, len(part), amount.mean(), amount.median(), rate.mean(), rate.median(),
                     100 * amount.eq(0).mean()))
    firm = pd.DataFrame(rows, columns=["sample", "N", "mean_value", "median_value",
                                      "mean_output_pct", "median_output_pct", "zero_rate_pct"])
    types = matched.groupby("itu_publication", as_index=False).agg(
        N=("serial_no", "size"), mean_value=("tm_value_real", "mean"),
        median_value=("tm_value_real", "median"),
    )
    return firm, types


def run(data_dir, output, stage, decisions, checkpoint=None):
    data_dir = data_dir.resolve(strict=True)
    marks, panel, dates = load_inputs(data_dir)
    missing = missingness(marks, panel)
    if stage == "check":
        print(f"Python {sys.version.split()[0]}, pandas {pd.__version__}, NumPy {np.__version__}")
        print(f"商标行数 {len(marks)}，证券年度行数 {len(panel)}，主键和类型检查通过。")
        print(missing.to_string(index=False))
        return
    first = 0 if checkpoint is None else 1
    upto = {"q9": 1, "q10": 3, "q11": 4, "all": 4}[stage]
    expected = ("earliest", "panel", "missing", "sample")
    for i in range(first, upto):
        require(decisions[i] == expected[i], f"请按题意检查第 {i+1} 个 TODO。")
    require(checkpoint is None or stage in ("q10", "q11"), "交接表只用于 Q10/Q11。")
    audit, flow, matched = q9(marks, panel, dates)
    if checkpoint is not None:
        recovery = pd.read_csv(checkpoint, dtype={"serial_no": "string"})
        require(recovery.columns.tolist() == CHECKPOINT, "交接表格式不符。")
        pd.testing.assert_frame_equal(
            recovery.sort_values("serial_no").reset_index(drop=True),
            matched.reset_index(drop=True), check_dtype=False, check_exact=True,
        )
        matched = recovery
    by_file = {}
    if stage in ("q9", "all"):
        by_file.update({"q9-records.csv": audit, "q9-flow.csv": flow,
                        "q9-missing.csv": missing, "q9-checkpoint.csv": matched})
    if upto >= 3:
        annual, checks = q10(matched, panel)
        if stage in ("q10", "all"):
            by_file.update({"q10-annual.csv": annual, "q10-checks.csv": checks})
    if upto >= 4:
        firm, types = q11(matched, annual)
        by_file.update({"q11-firm.csv": firm, "q11-types.csv": types})
    output = output.resolve()
    require(output != data_dir and not output.is_relative_to(data_dir), "使用输入目录之外的输出目录。")
    require(not any((output / n).exists() for n in by_file), "结果文件已存在。请换一个输出目录。")
    output.mkdir(parents=True, exist_ok=True)
    for name, frame in by_file.items():
        with (output / name).open("x", encoding="utf-8", newline="") as handle:
            frame.to_csv(handle, index=False, float_format="%.15g")
    print(f"{stage} 完成。查看 " + "、".join(by_file))


def cli(default_input, decisions, default_stage):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", nargs="?", choices=STAGES, default=default_stage)
    parser.add_argument("--input-dir", type=Path, default=default_input)
    parser.add_argument("--output-dir", type=Path, default=Path("../results"))
    parser.add_argument("--checkpoint", type=Path)
    a = parser.parse_args()
    try:
        run(a.input_dir, a.output_dir, a.stage, decisions, a.checkpoint)
    except (OSError, ValueError, AssertionError, TypeError) as err:
        parser.exit(1, f"{err}\n")
