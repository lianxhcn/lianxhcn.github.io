"""CGHM2027 R06, classroom excerpt from R03 via R04: public-table calculation and separate fictional toy example.

Uses Python standard library only. No V2 rows, no true borrower-level data.
Keep paper-summary.json next to this module. All paper amounts are approximate
because published shares and means were rounded; counts are exact as reported.
"""
from decimal import Decimal as D
from pathlib import Path
import json

SOURCE = Path(__file__).with_name("paper-summary.json")

def paper_results(data):
    """计算论文公开统计；用 Decimal 保留公布小数的精度，不重归一化份额。"""
    assert data["data_nature"] == "PAPER-PUBLISHED"
    n = data["test_n"]
    groups = data["table_4c_and_a5"]
    share_sum = sum(D(g["share"]) for g in groups)
    rows = data["table_4a_percent_of_all_test_candidates"]
    results = {"test_n": n, "share_sum_as_published": share_sum}
    for label, flag in (("default_model", "approved_default_rule"),
                        ("profits_model", "approved_profit_rule")):
        per_candidate = sum(D(g["share"]) * D(g["mean_monthly_mxn"])
                            for g in groups if g[flag])
        approved = sum(data["table_a9_approved_counts"][label])
        approved_default = D(rows[label]["approved_default"])
        approved_nondefault = D(rows[label]["approved_nondefault"])
        results[label] = {
            "n_approved": approved,
            "approval_rate": D(approved) / D(n),
            "approved_default_rate_from_rounded_table4a":
                approved_default / (approved_default + approved_nondefault),
            "approx_mxn_per_candidate_month": per_candidate,
            "approx_portfolio_mxn_per_month": per_candidate * n,
            "approx_mxn_per_approved_month": per_candidate * n / approved,
        }
    d, p = results["default_model"], results["profits_model"]
    assert p["approx_mxn_per_candidate_month"] != 0
    results["approx_default_over_profit"] = (
        d["approx_mxn_per_candidate_month"] / p["approx_mxn_per_candidate_month"])
    results["approx_profit_minus_default_per_candidate_month"] = (
        p["approx_mxn_per_candidate_month"] - d["approx_mxn_per_candidate_month"])
    results["approx_profit_minus_default_portfolio_month"] = (
        p["approx_portfolio_mxn_per_month"] - d["approx_portfolio_mxn_per_month"])
    results["default_minus_profit_approval_count"] = d["n_approved"] - p["n_approved"]
    results["default_minus_profit_approval_percentage_points"] = (
        (d["approval_rate"] - p["approval_rate"]) * 100)
    # 拒绝 = 预测违约正类。四格的数值为占全部测试候选人的百分比。
    r = rows["default_model"]
    tp, fp, fn, tn = (D(r[k]) for k in ("rejected_default", "rejected_nondefault",
                                       "approved_default", "approved_nondefault"))
    total = tp + fp + fn + tn
    results["default_classifier_at_paper_threshold"] = {
        "precision": tp / (tp + fp),
        "recall": tp / (tp + fn),
        "f1": 2 * tp / (2 * tp + fp + fn),
        "accuracy": (tp + tn) / total,
        "accuracy_if_predict_all_nondefault": (tn + fp) / total,
    }
    results["published_ratio_ci95"] = data["table_3"]["ratio_ci95"]
    return results


# ILLUSTRATIVE, separate from PAPER-PUBLISHED and from V2.
# 虚构预测概率及月利润（任意货币单位），同分代表同审批规则。
# 不对应任何实际客户，不是文献校准数据。
TOY_VALIDATION = [("0.05", 8), ("0.10", 4), ("0.20", -18),
                  ("0.20", 12), ("0.35", -9), ("0.65", 5)]
TOY_TEST = [("0.08", 7), ("0.10", -4), ("0.20", 15), ("0.40", -13)]


def apply_toy_policy(rows, policy):
    """在给定候选集上应用固定规则：全拒、全批或 <= 某阈值。"""
    kind, cutoff = policy
    assert kind in {"none", "all", "cutoff"}
    picked = [D(profit) for score, profit in rows
              if kind == "all" or (kind == "cutoff" and D(score) <= cutoff)]
    return {"n": len(rows), "approved": len(picked),
            "portfolio_profit": sum(picked, D(0)),
            "profit_per_candidate": sum(picked, D(0)) / len(rows)}


def choose_toy_policy(validation):
    """只用验证集枚举候选阈值；遇同分不拆组，利润并列优先少审批。"""
    cuts = sorted({D(score) for score, _ in validation})
    policies = [("none", None)] + [("cutoff", c) for c in cuts[:-1]] + [("all", None)]
    records = [(policy, apply_toy_policy(validation, policy)) for policy in policies]
    best = max(records, key=lambda row: (row[1]["portfolio_profit"], -row[1]["approved"]))
    return best, records
