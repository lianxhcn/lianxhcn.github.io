;(() => {
  const id = (x) => document.getElementById(x),
    all = (q) => [...document.querySelectorAll(q)],
    put = (k, v) => {
      id(k).textContent = v
    }
  function overflow() {
    all(".pane:not([hidden]) figure .scroll").forEach((a) =>
      a.parentElement.classList.toggle(
        "wide",
        a.scrollWidth > a.clientWidth + 2
      )
    )
  }
  window.addEventListener("resize", overflow)
  function mark() {
    let target = location.hash.slice(1)
    if (target === "images") {
      id("images").open = true
      id("images").scrollIntoView()
      return
    }
    let pane = id(target)?.closest(".pane") || id("home")
    all(".pane").forEach((a) => (a.hidden = a !== pane))
    pane.querySelectorAll("img").forEach((el) => (el.loading = "eager"))
    overflow()
    const dest = id(target)
    document.title =
      (pane.id === "guide"
        ? "先买后付 · 课程与材料"
        : pane.querySelector("h1").textContent) +
      " | " +
      document.querySelector(".brand b").textContent
    document.querySelector(".skip").href = "#" + pane.id
    id("up").href = "#" + pane.id
    const targetSide = pane.querySelector(".side")
    if (targetSide) targetSide.scrollTop = 0
    if (dest && dest !== pane && pane.contains(dest)) {
      for (
        let parent = dest.parentElement;
        parent;
        parent = parent.parentElement
      )
        if (parent.tagName === "DETAILS") parent.open = true
      if (dest.tagName === "DETAILS") dest.open = true
      dest.scrollIntoView({ block: "start" })
    } else window.scrollTo(0, 0)
    active()
  }
  function active() {
    const homeview = !id("home").hidden
    const current = homeview
      ? ["cases", "map", "resources", "design", "future"]
          .filter((k) => id(k).getBoundingClientRect().top < 138)
          .pop() || "home"
      : "cases"
    all("header nav a").forEach((a) =>
      a.hash === "#" + current
        ? a.setAttribute("aria-current", "location")
        : a.removeAttribute("aria-current")
    )
    if (id("read").hidden) return
    const links = all('#read .side a[href^="#"]').filter((a) =>
      id(a.hash.slice(1))?.closest("#read")
    )
    const last =
      links
        .filter((a) => id(a.hash.slice(1)).getBoundingClientRect().top < 135)
        .pop() || links[0]
    links.forEach((a) =>
      a === last
        ? a.setAttribute("aria-current", "location")
        : a.removeAttribute("aria-current")
    )
  }
  window.addEventListener("hashchange", mark)
  document.addEventListener("click", (evt) => {
    const link = evt.target.closest('a[href^="#"]')
    if (link && link.hash === location.hash) {
      evt.preventDefault()
      mark()
    }
  })
  window.addEventListener("scroll", active, { passive: true })
  document.querySelector("#read .print").onclick = () => window.print()
  all("[data-n]").forEach(
    (btn) =>
      (btn.onclick = () => {
        let few = +btn.dataset.n === 4
        all("[data-n]").forEach((n) =>
          n.setAttribute("aria-pressed", n === btn)
        )
        id("first").classList.toggle("reduce", few)
        put("rate", few ? "3 / 4 = 75%" : "3 / 6 = 50%")
        put(
          "explain",
          few
            ? "四人下过单，丙后来全部取消。"
            : "乙和己没有下单，也在结账名单里。"
        )
      })
  )
  const num = (x) =>
      Math.abs(x).toLocaleString("en-US", { maximumFractionDigits: 2 }),
    signed = (x) => (x < 0 ? "−" : x > 0 ? "+" : "") + num(x)
  function order(cancel) {
    put("redo-print", "取消金额为 " + cancel + " 欧元")
    all("[data-cancel]").forEach((n) =>
      n.setAttribute("aria-pressed", +n.dataset.cancel === cancel)
    )
    let extra = 80 - cancel,
      no = 100 + extra,
      sale = no + 120
    put(
      "sold",
      "六人合计购买 " + sale + " 欧元，" + (extra ? 4 : 3) + " 人成交。"
    )
    put("groupdelta", "每位结账顾客相差 " + signed((120 - no) / 3) + " 欧元")
    put(
      "recalc",
      "允许组 120 ÷ 3 = 40 欧元。禁用组 " +
        no +
        " ÷ 3 ≈ " +
        num(no / 3) +
        " 欧元。差额为允许组减禁用组。"
    )
    put(
      "remark",
      extra
        ? "丙现在有 60 欧元的有效购买额，禁用组也有两人成交。两组的成交率相同了，人均购买额为什么仍有差别？"
        : "丙和乙的购买额都是零。丙有一笔订单，乙却从未下单。只查订单表，会漏掉谁？"
    )
  }
  id("orderreset").onclick = () => order(80)
  all("[data-cancel]").forEach(
    (b) => (b.onclick = () => order(+b.dataset.cancel))
  )
  order(80)
  const inputs = ["margin", "growth", "substitute", "fee"]
  function budget() {
    const [m, g, s, f] = inputs.map((q) => +id(q).value),
      inc = g * 1e4,
      sw = s * 1e4,
      cost = (inc + sw) * 0.02057,
      save = sw * 0.009,
      goods = (m / 100) * inc
    const calc = (r) =>
        Math.round(((r / 100) * inc - cost + save - f) * 100) / 100,
      net = calc(m)
    ;["mv", "gv", "sv", "fv"].forEach((v, i) =>
      put(v, [m + "%", g + "%", s + "%", num(f) + " 欧元"][i])
    )
    put("net", signed(net) + " 欧元")
    put("add", signed(goods))
    put("cost", signed(-cost))
    put("saved", signed(save))
    put("maint", signed(-f))
    put(
      "netexplain",
      "按全年新增销售 " +
        num(inc) +
        " 欧元、转用金额 " +
        num(sw) +
        " 欧元计算，" +
        (net === 0
          ? "两种方案利润相同。"
          : net > 0
            ? "保留服务的预计利润较高。"
            : "取消服务的预计利润较高。") +
        "以上均为课堂测算。"
    )
    let y0 = calc(0),
      y1 = calc(35),
      hi = Math.ceil(Math.max(y1, 0) / 10000) * 10000,
      lo = Math.floor(Math.min(y0, 0) / 10000) * 10000
    if (hi === lo) {
      hi = 10000
      lo = -10000
    }
    const step = Math.max(1, Math.ceil((hi - lo) / 50000)) * 10000
    lo = Math.floor(lo / step) * step
    hi = Math.ceil(hi / step) * step
    const X = (x) => 74 + (485 * x) / 35,
      Y = (y) => 46 + (207 * (hi - y)) / (hi - lo)
    let a = "",
      line = (x, y, xx, yy, c, w = 1, d = "") => {
        a +=
          '<line x1="' +
          x +
          '" y1="' +
          y +
          '" x2="' +
          xx +
          '" y2="' +
          yy +
          '" stroke="' +
          c +
          '" stroke-width="' +
          w +
          '" stroke-dasharray="' +
          d +
          '"/>'
      },
      lab = (x, y, t, align = "middle") => {
        a +=
          '<text x="' +
          x +
          '" y="' +
          y +
          '" text-anchor="' +
          align +
          '" fill="#243f47">' +
          t +
          "</text>"
      }
    lab(8, 21, "利润差 (万欧元)", "start")
    for (let y = lo; y <= hi; y += step) {
      line(
        X(0),
        Y(y),
        X(35),
        Y(y),
        y === 0 ? "#364e57" : "#d8e1e4",
        y === 0 ? 2 : 1
      )
      lab(61, Y(y) + 6, y / 10000, "end")
    }
    for (let j = 0; j <= 35; j += 5) lab(X(j), 277, j + "%")
    lab(320, 308, "商品贡献率")
    line(X(0), Y(y0), X(35), Y(y1), "#0754c8", 3.5)
    line(X(m), Y(net), X(m), 253, "#86602f", 1.8, "4 5")
    a +=
      '<circle cx="' +
      X(m) +
      '" cy="' +
      Y(net) +
      '" r="7" stroke="white" stroke-width="2" fill="#e55700"/>'
    id("axes").innerHTML = a
    put(
      "plotdesc",
      "贡献率从 0% 到 35%，利润差从 " +
        signed(y0) +
        " 变为 " +
        signed(y1) +
        " 欧元。当前贡献率 " +
        m +
        "%，利润差 " +
        signed(net) +
        " 欧元。"
    )
  }
  inputs.forEach((q) => (id(q).oninput = budget))
  all("[data-rate]").forEach(
    (t) =>
      (t.onclick = () => {
        id("margin").value = t.dataset.rate
        budget()
      })
  )
  id("half").onclick = () => {
    id("growth").value = 10.5
    budget()
  }
  id("reset").onclick = () => {
    inputs.forEach((q, i) => (id(q).value = [20, 21, 39, 2000][i]))
    budget()
  }
  budget()
  mark()
  if (document.readyState !== "complete")
    window.addEventListener("load", mark, { once: true })
})()

document
  .querySelectorAll('.pane[data-case]:not([data-case="bnpl"])')
  .forEach((root) => {
    const page = root.dataset.case,
      $ = (q) => root.querySelector(q),
      all = (q) => [...root.querySelectorAll(q)],
      box = $(".feedback")
    const value = (k) => Number($("#" + page + "-" + k).value)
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
        const threshold = $("#credit-threshold")
        $("#credit-print").textContent =
          "审批门槛为 " + threshold.selectedOptions[0].text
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
        $("#terra-print").textContent =
          "观察类别 " + (selected.map((i) => names[i]).join("、") || "未选择")
        let hits = [],
          grid = "<span>从 / 到</span><b>A</b><b>B</b><b>C</b>"
        matrix.forEach((row, i) => {
          grid += "<b>" + names[i] + "</b>"
          row.forEach((amount, j) => {
            const on = selected.includes(i) || selected.includes(j)
            if (on) hits.push(amount)
            grid +=
              '<span role="img" class="' +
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
      sections = all(
        "article section, article #terra-lab, article #credit-lab, article #terra-ledger"
      )
    function locate() {
      if (root.hidden) return
      let active = sections[0]
      for (const section of sections)
        if (section.getBoundingClientRect().top < 135) active = section
      if (innerHeight + scrollY >= document.documentElement.scrollHeight - 5)
        active = sections[sections.length - 1]
      jumps.forEach((a) => {
        if (a.hash === "#" + active.id) {
          a.setAttribute("aria-current", "location")
          const p = a.parentElement,
            r = a.getBoundingClientRect(),
            q = p.getBoundingClientRect()
          if (
            p.scrollHeight > p.clientHeight &&
            (r.top < q.top || r.bottom > q.bottom)
          )
            p.scrollTop += r.top - q.top - 55
        } else a.removeAttribute("aria-current")
      })
    }
    addEventListener("scroll", locate, { passive: true })
    locate()

    window.addEventListener("hashchange", locate)
  })
;(() => {
  const data = {
      UST: {
        names: [
          "Admin",
          "Anchor",
          "Bridge",
          "CEX",
          "DEX",
          "DeFi",
          "Other",
          "TFL",
        ],
        mat: [
          [
            7.1712189256668495, 0.2251083658488247, 0.06290279982529022,
            1.0253408245453943, 0.14424588374757777, 0.1581798104030751,
            3.5507056146244143, 11.663515210033317,
          ],
          [
            0.012150935907124514, 1.5170697045555226, 5.545069384280683e-5,
            0.021477834036530995, 0.02213569217821942, 10.222343572319332,
            69.92224841664, 0.4539953028764314,
          ],
          [
            3.340964293999082e-5, 0.0190578804055069, 0.6175351730306409,
            0.7522222407027217, 0.00030362273937153766, 1.7823007032587352,
            13.407502729974176, 0.43117168294266034,
          ],
          [
            0.0008812480926010525, 0.06767796307621897, 0.420879881927821,
            20.323962240701135, 0.0006067087320018062, 0.2103861695977504,
            19.38198374348653, 0.19419216026478026,
          ],
          [
            0.3391122800162952, 0.025252314265940583, 0.001614516395378523,
            0.0008522387047293788, 2.536599409048096, 1.4948412114190308,
            14.662342240260829, 0.015866711508686956,
          ],
          [
            0.13226983881689305, 11.741215861599903, 0.5282748285096923,
            0.028302973063505245, 2.41082765560089, 1.9413382505541688,
            4.438196566487576, 0.0005801716035351548,
          ],
          [
            20.795670719444153, 80.31282618855721, 11.3218325582846,
            15.59338478769557, 13.920687868961222, 4.735518282271188,
            7.766738322122396, 0.503350457765534,
          ],
          [
            1.1178248866216896, 1.1742039911927884, 4.941957106806896,
            3.558381776342314, 0.20111923049852215, 0.014584427596196159,
            2.075491883413829, 7.111091249816923,
          ],
        ],
      },
      LUNA: {
        names: [
          "Admin",
          "Anchor",
          "Bridge",
          "CEX",
          "DEX",
          "DeFi",
          "Other",
          "TFL",
        ],
        mat: [
          [
            17.31782300037167, 0.14396487211315248, 0.0001955693450200014,
            0.040728991306536906, 0.12108666700739187, 2.211771448065203,
            21.16694604837164, 3.2244797100138562,
          ],
          [
            4.021764906519933, 0.002922018903144645, 0.0, 0.0, 0.0, 0.0,
            3.006938032056595, 0.0,
          ],
          [
            9.578474483537515e-6, 3.075123498131709e-5, 0.002257015430665441,
            0.10318625794761895, 0.0003633771239134117, 1.3568260355113661e-5,
            0.5742608223669812, 0.07531108185966698,
          ],
          [
            0.3781984001087668, 9.913042027068972e-6, 0.24793930661306665,
            25.05391023812528, 0.00012790494398770097, 0.0852623267045048,
            11.88453175341277, 5.694866682526178,
          ],
          [
            0.41314403930432186, 2.519849086857446e-6, 0.00024330829181649352,
            0.4033020361318807, 3.7624947369751873, 1.3603812552462715,
            14.100005425209394, 2.0440389794451788,
          ],
          [
            1.474324565184024, 1.2508372112396875, 1.5988825763232098e-10,
            0.011482879724387203, 1.4773275721451662, 1.8467557490517112,
            1.8873093936509278, 0.0,
          ],
          [
            7.166128233397481, 2.614398921250307, 0.5062749404980613,
            15.22495420790362, 16.997175150948433, 2.227696731050147,
            13.882462470350726, 2.236918531171919,
          ],
          [
            17.527667366269604, 0.012544541959098817, 0.00754829171785908,
            0.7745470662652298, 0.06365288939610136, 0.006221473179123818,
            1.9466227814026222, 9.45053667269205,
          ],
        ],
      },
    },
    by = (id) => document.getElementById(id)
  function show() {
    const token = by("nettoken").value,
      name = by("netname").value,
      { names, mat } = data[token]
    const idx = names.indexOf(name),
      sum = (v) => v.reduce((a, b) => a + b, 0)
    const row = mat[idx],
      col = mat.map((r) => r[idx]),
      out = sum(row),
      into = sum(col)
    const fmt = (v) => (v > 0 && v < 0.00005 ? "&lt;0.0001" : v.toFixed(4))
    by("netoutput").innerHTML =
      '<figure id="terra-tab-ledger" class="tbl"><figcaption id="ledger-caption"><a class="permalink" href="#terra-tab-ledger" title="定位到交易表">' +
      token +
      " 与 " +
      name +
      ' 有关的转账 (十亿美元)</a></figcaption><div class="scroll" tabindex="0" role="region" aria-labelledby="ledger-caption"><table aria-labelledby="ledger-caption"><thead><tr><th scope="col">对方类别</th><th scope="col">' +
      name +
      ' 转出</th><th scope="col">' +
      name +
      " 收到</th></tr></thead><tbody>" +
      names
        .map(
          (n, j) =>
            "<tr" +
            (j === idx ? ' class="selected"' : "") +
            '><th scope="row">' +
            n +
            "</th><td>" +
            fmt(row[j]) +
            "</td><td>" +
            fmt(col[j]) +
            "</td></tr>"
        )
        .join("") +
      '<tr><th scope="row">合计</th><td>' +
      fmt(out) +
      "</td><td>" +
      fmt(into) +
      "</td></tr></tbody></table></div><small>注：同类转账为 " +
      fmt(row[idx]) +
      " 十亿美元。行、列按发起方和接收方确定。原表未出现的类别组合在此按零填入。</small></figure>"
  }
  function restoreLedger() {
    by("nettoken").value = "UST"
    by("netname").value = "Anchor"
    show()
  }
  by("ledger-reset").addEventListener("click", restoreLedger)
  for (const k of ["netname", "nettoken"])
    by(k).addEventListener("change", show)
  restoreLedger()
})()

// Progressive enhancement. Leave the precomputed lesson visible if initialization fails.
document.documentElement.classList.add("labs-ready")
window.dispatchEvent(new Event("resize"))
if (location.hash) {
  const target = document.getElementById(location.hash.slice(1))
  if (target && !target.classList.contains("pane"))
    target.scrollIntoView({ block: "start" })
}
