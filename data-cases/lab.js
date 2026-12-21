"use strict"
;(() => {
  const $ = (s) => document.querySelector(s),
    all = (s) => Array.from(document.querySelectorAll(s))
  const featured = $(".feature#first")
  if (featured) {
    all("[data-n]").forEach((button) =>
      button.addEventListener("click", () => {
        const value = button.dataset.n
        all("[data-n]").forEach((b) =>
          b.setAttribute("aria-pressed", String(b === button))
        )
        featured.classList.toggle("reduce", value === "4")
        $("#rate").textContent = value === "4" ? "3 / 4 = 75%" : "3 / 6 = 50%"
        $("#explain").textContent =
          value === "4"
            ? "丙取消了整单，四名下单者中三人成交。"
            : "乙和己没有下单，也在结账名单里。"
      })
    )
    return
  }
  if (!$(".article")) return
  const page = $(".article").dataset.case,
    box = $(".feedback")
  const value = (id) => Number($("#" + id).value)
  const fmt = (n, d = 0) =>
    n.toLocaleString("zh-CN", {
      minimumFractionDigits: d,
      maximumFractionDigits: d,
    })
  const report = (title, total, note) => {
    box.innerHTML =
      "<span>" +
      title +
      "</span><strong>" +
      total +
      "</strong><small>" +
      note +
      "</small>"
  }
  function run() {
    all("input[type=range]").forEach((input) => {
      $('output[for="' + input.id + '"]').value = input.value
    })
    if (page === "bnpl") {
      const fee = value("fee"),
        g = value("margin"),
        cost = 600000 * 0.02057 - 390000 * 0.009 + fee
      const result = Math.round((210000 * g) / 100 - cost)
      report(
        "保留服务相对停办的年度利润差",
        (result > 0 ? "+" : "") + fmt(result) + " 欧元",
        "新增销售贡献 " +
          fmt((210000 * g) / 100) +
          " 欧元，净增成本 " +
          fmt(cost) +
          " 欧元。盈亏平衡的商品贡献率约为 " +
          fmt((cost / 210000) * 100, 2) +
          "%。"
      )
    }
    if (page === "payt") {
      const scale = (40000 * 52 * 0.45359237) / 1000,
        c = value("cut") * scale,
        r = value("recycle") * scale
      const saving = 40 * c - 30 * r - 60000
      report(
        "实施收费相对维持原制度的年度净节支",
        fmt(saving) + " 美元",
        "少运 " +
          fmt(c, 1) +
          " 公吨普通垃圾，节省 " +
          fmt(c * 40) +
          " 美元。新增回收支出 " +
          fmt(r * 30) +
          " 美元，管理费 60,000 美元。负值表示支出增加，未计标签收入。"
      )
    }
    if (page === "trademarks") {
      const n = value("events"),
        p = value("prior") / 100,
        total = 800 / (1 - p)
      report(
        "单项名义估值",
        fmt(total / n, 2) + " 万美元",
        "800 万美元 ÷ " +
          fmt(1 - p, 2) +
          " ÷ " +
          n +
          "。按上述假设，全部相关事件的合计估值为 " +
          fmt(total, 2) +
          " 万美元。"
      )
    }
    if (page === "credit") {
      const rows = [
        ["甲", 0.05, 8],
        ["乙", 0.1, 4],
        ["丙", 0.2, -18],
        ["丁", 0.2, 12],
        ["戊", 0.35, -9],
        ["己", 0.65, 5],
      ]
      const keep = rows.filter((r) => r[1] <= value("threshold")),
        total = keep.reduce((s, r) => s + r[2], 0)
      report(
        "批准 " + keep.length + " 人，验证集月利润合计",
        String(total) + " 个单位",
        "获批名单为" +
          (keep.map((r) => r[0]).join("、") || "空") +
          "。按全部六名候选人平均，每人贡献 " +
          fmt(total / 6, 2) +
          " 个单位。"
      )
    }
    if (page === "terra") {
      const selected = all(".lab input:checked").map((c) => Number(c.value))
      const names = ["A", "B", "C"],
        matrix = [
          [5, 12, 6],
          [8, 2, 0],
          [0, 4, 3],
        ]
      let hits = [],
        grid = "<span>从 / 到</span><b>A</b><b>B</b><b>C</b>"
      matrix.forEach((row, i) => {
        grid += "<b>" + names[i] + "</b>"
        row.forEach((amount, j) => {
          const on = selected.includes(i) || selected.includes(j)
          if (on) hits.push(amount)
          grid +=
            '<span class="' +
            (on ? "hit" : "") +
            '" aria-label="' +
            names[i] +
            " 到 " +
            names[j] +
            "，金额 " +
            amount +
            (on ? "，计入" : "，未计入") +
            '">' +
            (on ? "✓ " : "") +
            amount +
            "</span>"
        })
      })
      $(".matrix").innerHTML = grid
      const sum = hits.reduce((s, w) => s + w, 0)
      report(
        "联合覆盖率",
        sum + " / 40 = " + sum * 2.5 + "%",
        "带勾的单元格各计算一次。" +
          (hits.length
            ? "合计为 " + hits.join(" + ") + " = " + sum + "。"
            : "请选择至少一个类别。")
      )
    }
  }
  all(".lab input, .lab select").forEach((el) =>
    el.addEventListener("input", run)
  )
  $("[data-reset]").addEventListener("click", () => {
    all(".lab input").forEach((el) => {
      if (el.type === "checkbox") el.checked = el.defaultChecked
      else el.value = el.defaultValue
    })
    all(".lab select").forEach((el) => {
      el.selectedIndex = Array.from(el.options).findIndex(
        (o) => o.defaultSelected
      )
    })
    run()
  })
  $(".print").addEventListener("click", () => window.print())
  run()
  const jumps = all(".side a"),
    sections = all("article section")
  function locate() {
    let active = sections[0]
    for (const section of sections)
      if (section.getBoundingClientRect().top < 135) active = section
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 5)
      active = sections[sections.length - 1]
    jumps.forEach((a) => {
      if (a.hash === "#" + active.id) a.setAttribute("aria-current", "location")
      else a.removeAttribute("aria-current")
    })
  }
  addEventListener("scroll", locate, { passive: true })
  locate()
})()
