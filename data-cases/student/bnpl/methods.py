"""先买后付与电商盈利｜配套计算。金额用欧元，比例和组差按小数保存。
公开数据只有顾客层记录。下列函数不改写输入文件，也不导出顾客明细。
"""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import linalg, stats

SHA = "6a91fa47ab9c6399c5598c46f494ba3db33a99371b7cd7bd3a82dd0e8dcfe944"
SCORE = "internal_credit_score"
FILL = ["age", "countyDensity", "countyIncome", SCORE]
CONTROLS = ["cart_value"] + FILL
BASIC = ["conversion_past", "male", "device_mobile", "os_apple"] + [c+"_mis" for c in FILL]
FULL = BASIC + ["district", "clock_beforeNoon", "date"]


def locate(student):
    """可单发 student 文件夹，也可在教师包的根目录放数据。"""
    for d in [student, student.parent]:
        path = Path(d) / "data" / "data.dta"
        if path.is_file():
            if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
                raise ValueError("data.dta 的 SHA-256 不符。请核对 Zenodo 15114187 的文件版本。")
            return path
    raise FileNotFoundError("请把 Replication/Data/data.dta 放入 student/data/，再从这里运行。"
                            "前面的六人练习和最后的年度预算可独立完成。")


def check(value, target, hint, tol=1e-6):
    """输出反馈，留空不影响后续示例。"""
    if value is None:
        print("待完成。", hint)
        return False
    try:
        a, b = np.asarray(value, float), np.asarray(target, float)
        passed = a.shape == b.shape and np.allclose(a, b, rtol=0, atol=tol)
    except (TypeError, ValueError):
        passed = False
    print("数值相符。请解释经济含义。" if passed else "请再核对。"+hint)
    return bool(passed)


def cutoff(x, percentages):
    """与 Stata 默认分位数规则对齐。样本数乘分位概率恰为整数时，取相邻两值的均值。"""
    return np.percentile(x.dropna().to_numpy(float), percentages, method="averaged_inverted_cdf")


def controls(full_file):
    """回归专用副本。原记录中没有年龄、评分等，仍须保留其缺失信息。"""
    work = full_file.copy()
    work["district"] = work["district"].fillna(99999)
    for col in FILL:
        work[col+"_mis"] = work[col].isna().astype(int)
        work[col] = work[col].fillna(work[col].mean())
    return work


def sample(main, y):
    """复现 Table03.do 中完整规格的估计样本。同一行各列使用相同的记录。"""
    part = main.dropna(subset=[y, "Z"] + CONTROLS + FULL)
    before = len(part)
    while len(part):
        # 例如某日期只有一人。删掉这一人还可能使另一类变为单例，故须再检查。
        singleton = pd.Series(False, index=part.index)
        for c in FULL:
            singleton |= ~part[c].duplicated(keep=False)
        if not singleton.any():
            break
        part = part.loc[~singleton]
    if set(part.Z) != {0, 1}:
        raise ValueError("估计样本没有同时包含禁用组和允许组。")
    info = dict(outcome=y, base=len(main), nonmissing=main[y].count(), complete=before,
                singletons=before-len(part), n0=int(part.Z.eq(0).sum()),
                n1=int(part.Z.eq(1).sum()), n=len(part))
    return part, info


def ols(frame, y, z="Z"):
    """只有常数与一个二元变量的 OLS。用 HC1 方差，另用组均值核对系数。"""
    d = frame[[y, z]].dropna()
    if set(d[z]) != {0, 1} or len(d) <= 2:
        raise ValueError("请检查两组是否都有人且总人数大于 2。")
    X = np.column_stack([np.ones(len(d)), d[z]])
    Y = d[y].to_numpy(float)
    b = np.linalg.lstsq(X, Y, rcond=None)[0]
    u = Y - X @ b
    # 每一行的残差平方分别进入方差估计，允许两组方差不同。
    inv = np.linalg.inv(X.T @ X)
    xu = X * u[:, None]
    V = len(d)/(len(d)-2) * inv @ (xu.T @ xu) @ inv
    g = d.groupby(z)[y].agg(["size", "mean"])
    np.testing.assert_allclose(b, [g.loc[0, "mean"], g.loc[1, "mean"]-g.loc[0, "mean"]], atol=1e-8)
    return dict(n=len(d), n0=int(g.loc[0, "size"]), n1=int(g.loc[1, "size"]),
                mean0=g.loc[0, "mean"], mean1=g.loc[1, "mean"], b=b[1], se=np.sqrt(V[1, 1]))


def adjusted(frame, y, specification):
    """进阶。用 FWL 回归在相同记录上估计调整后差异，HC1 使用全设计矩阵的秩。"""
    if specification not in (2, 3):
        raise ValueError("调整规格请选择 2 或 3。")
    factors = BASIC if specification == 2 else FULL
    n = len(frame)
    x = frame[CONTROLS].to_numpy(float)
    x = (x - x.mean(axis=0))/np.where(x.std(axis=0) == 0, 1, x.std(axis=0))
    groups = pd.get_dummies(frame[factors], columns=factors, dtype=float, drop_first=True)
    W = np.column_stack([np.ones(n), x, groups.to_numpy()])
    # 将 Z 和 Y 分别对相同的其他解释变量回归，保留两列残差。
    zy = frame[["Z", y]].to_numpy(float)
    co, _, r, _ = linalg.lstsq(W, zy, cond=1e-10, lapack_driver="gelsy")
    z0, y0 = (zy - W @ co).T
    zz = z0 @ z0
    if zz < 1e-10 or n <= r+1:
        raise ValueError("控制后缺少足够的组别差异或自由度。")
    b = (z0 @ y0)/zz
    se = np.sqrt(((z0 * (y0 - b*z0))**2).sum() * n/(n-r-1))/zz
    return dict(n=n, b=b, se=se, rank=int(r)+1)


def score_table(scored):
    """沿用作者 Figure02A/B 的两种样本。先统一分组，再对左图筛选。"""
    rows = []
    for q, g in scored.groupby("quintile"):
        choice = g.loc[g["pick"], "bnpl_selected"]
        if choice.isna().any() or len(choice) < 2:
            raise ValueError("请核对选择样本。")
        left = choice.mean()
        left_hw = stats.t.ppf(.975, len(choice)-1)*choice.sem()
        m = ols(g, "conversion")
        right_hw = stats.t.ppf(.975, m["n"]-2)*m["se"]
        rows.append(dict(q=int(q), n_select=len(choice), selection=left,
                         selection_lo=left-left_hw, selection_hi=left+left_hw,
                         n_off=m["n0"], n_on=m["n1"], conversion_off=m["mean0"],
                         conversion_on=m["mean1"], effect=m["b"], effect_lo=m["b"]-right_hw,
                         effect_hi=m["b"]+right_hw, score_min=g[SCORE].min(),
                         score_max=g[SCORE].max(), se=m["se"]))
    return pd.DataFrame(rows)


def plot_scores(t):
    """生成两幅同序图。返回一个 Figure，屏幕无中文字体时改用英文标注。"""
    from matplotlib import font_manager as fm
    from matplotlib.figure import Figure
    fonts = {f.name for f in fm.fontManager.ttflist}
    cn = next((s for s in ["Noto Sans CJK SC","Source Han Sans SC","Microsoft YaHei",
                            "SimHei","PingFang SC","WenQuanYi Zen Hei","Noto Sans CJK JP"]
               if s in fonts), None)
    family = cn or "DejaVu Sans"
    titles = (["(a) 选择 BNPL 的比例 (%)", "(b) 允许组与禁用组的成交率差 (百分点)"] if cn
              else ["(a) BNPL choice (%)", "(b) Conversion difference (percentage points)"])
    labels = (["第 1 组 (低分)", "第 2 组", "第 3 组", "第 4 组", "第 5 组 (高分)"] if cn
              else ["1 (low)", "2", "3", "4", "5 (high)"])
    fig = Figure(figsize=(10, 3.8), dpi=130, facecolor="white")
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=.128, right=.976, top=.82, bottom=.12, wspace=.16)
    for i, (axis, col) in enumerate(zip(axes, ["selection", "effect"])):
        x = t[col].to_numpy()*100
        lo, hi = t[col+"_lo"].to_numpy()*100, t[col+"_hi"].to_numpy()*100
        y = t.q.to_numpy()
        if i:
            axis.axvline(0, c="#404040", lw=1, ls="--")
        axis.errorbar(x, y, xerr=[x-lo, hi-x], fmt=["o","s"][i],
                      color=["#176185","#75521D"][i], capsize=4, ms=6, lw=1.6)
        for a, b in zip(x, y):
            axis.text(a, b-.23, f"{a:.2f}", ha="center", va="bottom", fontsize=9, color="#111111")
        axis.set_title(titles[i], fontfamily=family, fontsize=11, color="#111111", pad=12)
        axis.set_yticks(y, labels if not i else [""]*len(y), fontfamily=family)
        axis.set_ylim(5.5,.28)
        axis.set_axisbelow(True)
        axis.grid(axis="x", c="#e2e2e2", lw=.7)
        axis.spines[["left","right","top"]].set_visible(False)
        axis.tick_params(axis="y", length=0)
        axis.set_xlim((51.5,58) if i == 0 else (-5,25))
    return fig


# 以下函数只为练习提供反馈。可以留到完成题目后再阅读。
def check_order(revised, base, roster):
    fields = ["count","total","conversion"]
    target = base.assign(total=base.total.where(base.customer.ne("丙"), 0),
                         conversion=base.conversion.where(base.customer.ne("丙"), 0))
    hint = "核对六人名单、分组和三项结果。丙下过几次单，还有多少有效金额？"
    if revised is None:
        return check(None, [], hint)
    try:
        v = revised.set_index("customer")
        if len(v)!=len(roster) or not v.index.is_unique or not v.loc[roster.customer,"Z"].eq(
                roster.set_index("customer").Z).all():
            raise ValueError()
        return check(v.loc[roster.customer, fields], target[fields], hint)
    except (KeyError,ValueError,AttributeError,TypeError):
        print(hint)
        return False


def check_selection(mask, raw):
    hint = "请提交对齐原数据的布尔序列。检查两种实验条件和全零行。"
    if mask is not None and (not isinstance(mask, pd.Series) or not mask.index.equals(raw.index)
                             or not pd.api.types.is_bool_dtype(mask.dtype)):
        print(hint)
        return False
    return check(mask, raw[["control_group","bnpl_off"]].sum(axis=1).eq(1), hint)


def audit_grid(original, buyers):
    return [[ols(f.assign(Z=buyers.Z), col)["b"] for col in ("total","intensive")]
            for f in (original, buyers)]


def check_money(grid, raw_gap, raw, buyers, all_customers):
    ok1 = check(grid, audit_grid(raw.loc[buyers.index], buyers),
                "固定成交名单。行按处理顺序，列按金额字段。", tol=.0001)
    ref = ols(raw.loc[all_customers.index].assign(Z=all_customers.Z),"total")["b"]
    ok2 = check(raw_gap, ref, "全体差额只改金额，不要改人。", tol=.0001)
    return ok1 and ok2


def check_contrast(values, groups):
    edge = groups.iloc[[0, -1]]
    ref = -edge.effect.diff().iloc[-1] + np.array([0,-1.96,1.96])*np.linalg.norm(edge.se)
    return check(values, 100*ref, "检查顺序、区间的标准误和百分点换算。", tol=.005)

