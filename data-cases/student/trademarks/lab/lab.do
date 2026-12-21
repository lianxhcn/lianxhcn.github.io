* 教学构造数据。起始程序传入四个选择，每题只写自己的 CSV。
version 16.0
clear all
set more off
args data out stage date_rule panel_base unknown denom checkpoint
if !inlist("`stage'","check","q9","q10","q11","all") exit 198
if "`stage'" != "check" {
    if "`date_rule'" != "earliest" & "`checkpoint'" == "" {
        display as error "Check TODO 1."
        exit 198
    }
    if inlist("`stage'","q10","q11","all") {
        if "`panel_base'" != "panel" | "`unknown'" != "missing" {
            display as error "Check TODO 2 and TODO 3."
            exit 198
        }
    }
    if inlist("`stage'","q11","all") & "`denom'" != "sample" {
        display as error "Check TODO 4."
        exit 198
    }
    if "`data'" == "`out'" exit 198
    local files
    if inlist("`stage'","q9","all") {
        local files q9-flow q9-records q9-missing q9-checkpoint
    }
    if inlist("`stage'","q10","all") {
        local files `files' q10-annual q10-checks
    }
    if inlist("`stage'","q11","all") {
        local files `files' q11-firm q11-types
    }
    foreach f of local files {
        capture confirm new file "`out'/`f'.csv"
        if _rc == 602 {
            display as error "Existing result: `f'. Use another directory."
            exit 602
        }
    }
    capture mkdir "`out'"
}

tempfile panel missing flows q9ok grouped
tempname mf ff checkf statf
postfile `mf' str12 input str28 field long missing_n using "`missing'"
import delimited using "`data'/firm_year.csv", clear varnames(1) asdouble
isid permno year
assert permno > 0 & permno == floor(permno)
assert inrange(year,1961,2016) & year == floor(year)
assert book_assets_real > 0 & !missing(book_assets_real)
assert inlist(coverage,"complete","unknown")
foreach v in permno year book_assets_real coverage {
    quietly count if missing(`v')
    post `mf' ("firm_year") ("`v'") (r(N))
}
local panel_n = _N
save "`panel'"

import delimited using "`data'/trademarks.csv", clear ///
    varnames(1) stringcols(1 3 4) asdouble
isid serial_no
assert strlen(strtrim(serial_no)) > 0
assert inlist(itu_publication,0,1)
assert permno > 0 & permno == floor(permno) if !missing(permno)
assert tm_value_real >= 0 if !missing(tm_value_real)
foreach v in serial_no registration_no publication_dt registration_dt ///
    permno gvkey itu_publication tm_value_real {
    quietly count if missing(`v')
    post `mf' ("trademarks") ("`v'") (r(N))
}
postclose `mf'
gen double pub = daily(publication_dt,"YMD")
gen double reg = daily(registration_dt,"YMD")
assert !missing(pub) if !missing(publication_dt)
assert !missing(reg) if !missing(registration_dt)
if "`stage'" == "check" {
    display "DGSS_CHECK marks=" _N " panel=" `panel_n' ///
        " Stata=" c(stata_version) " flavor=" c(flavor)
    use "`missing'", clear
    list, noobs
    exit
}

* Q9 按首个失败条件留痕，再检查证券年度是否进入骨架。
gen double event_dt = min(pub,reg)
format event_dt %tdCCYY-NN-DD
gen int year = year(event_dt)
gen str20 reason = "eligible"
postfile `ff' str20 step long remaining using "`flows'"
post `ff' ("input") (_N)
local steps missing_date outside_period not_registered ///
    missing_permno missing_value
local test1 "missing(event_dt)"
local test2 "!inrange(year,1961,2016)"
local test3 "(missing(registration_no) | registration_no <= 0)"
local test4 "missing(permno)"
local test5 "missing(tm_value_real)"
local i = 0
foreach fail of local steps {
    local ++i
    quietly replace reason = "`fail'" if reason == "eligible" & `test`i''
    quietly count if reason == "eligible"
    post `ff' ("`fail'") (r(N))
}
merge m:1 permno year using "`panel'", keep(master match) ///
    keepusing(coverage) generate(match_status)
replace reason = "unmatched_panel" ///
    if reason == "eligible" & match_status == 1
replace reason = "matched" if reason == "eligible" & match_status == 3
quietly count if reason == "matched"
post `ff' ("matched") (r(N))
postclose `ff'

if inlist("`stage'","q9","all") {
    preserve
    keep serial_no permno gvkey event_dt year reason
    order serial_no permno gvkey event_dt year reason
    sort serial_no
    export delimited using "`out'/q9-records.csv", datafmt
    use "`missing'", clear
    export delimited using "`out'/q9-missing.csv"
    use "`flows'", clear
    export delimited using "`out'/q9-flow.csv"
    restore
}
keep if reason == "matched"
keep serial_no permno year itu_publication tm_value_real
order serial_no permno year itu_publication tm_value_real
sort serial_no
save "`q9ok'"
if inlist("`stage'","q9","all") {
    export delimited using "`out'/q9-checkpoint.csv"
}
if "`stage'" == "q9" exit
if "`checkpoint'" != "" {
    import delimited using "`checkpoint'", clear ///
        varnames(1) stringcols(1) asdouble
    isid serial_no
    merge 1:1 serial_no permno year itu_publication tm_value_real ///
        using "`q9ok'", assert(match) nogen
    sort serial_no
    save "`q9ok'", replace
}

* Q10 用完整骨架左接，只在明确覆盖的证券年补齐派生量。
quietly summarize tm_value_real, meanonly
local all_value = r(sum)
gen double inc = cond(itu_publication == 0,tm_value_real,0)
gen double itu = cond(itu_publication == 1,tm_value_real,0)
collapse (count) count_valued=tm_value_real ///
    (sum) tm_value_sum_real=tm_value_real ///
    tm_value_inc_real=inc tm_value_itu_real=itu, by(permno year)
save "`grouped'"
use "`panel'", clear
merge 1:1 permno year using "`grouped'", assert(master match) nogen
assert _N == `panel_n'
quietly summarize tm_value_sum_real if coverage == "unknown", meanonly
local unknown_value = cond(r(N),r(sum),0)
foreach v in count_valued tm_value_sum_real ///
    tm_value_inc_real tm_value_itu_real {
    quietly replace `v' = 0 if coverage == "complete" & missing(`v')
    quietly replace `v' = . if coverage == "unknown"
}
replace tm_value_itu_real = . if year < 1989
gen double output_pct = 100 * tm_value_sum_real / book_assets_real
gen double inc_pct = 100 * tm_value_inc_real / book_assets_real
gen double itu_pct = 100 * tm_value_itu_real / book_assets_real
assert missing(itu_pct) if year < 1989
assert missing(output_pct) if coverage == "unknown"
quietly summarize tm_value_sum_real if coverage == "complete", meanonly
local known_value = r(sum)
assert abs(`all_value' - `known_value' - `unknown_value') <= 1e-9
sort permno year
if inlist("`stage'","q10","all") {
    export delimited using "`out'/q10-annual.csv"
    file open `checkf' using "`out'/q10-checks.csv", write text
    file write `checkf' "check,value" _n
    file write `checkf' "panel_keys," (_N) _n
    quietly count if coverage == "complete"
    file write `checkf' "coverage_complete," (r(N)) _n
    quietly count if coverage == "unknown"
    file write `checkf' "coverage_unknown," (r(N)) _n
    quietly count if tm_value_sum_real > 0 & tm_value_sum_real < .
    file write `checkf' "positive_keys," (r(N)) _n
    quietly count if tm_value_sum_real == 0
    file write `checkf' "zero_keys," (r(N)) _n
    file write `checkf' "matched_value," %24.16g (`all_value') _n
    file write `checkf' "complete_value," %24.16g (`known_value') _n
    file write `checkf' "unknown_observed_subtotal," ///
        %24.16g (`unknown_value') _n
    file write `checkf' "complete_money_equals_matched," ///
        (abs(`all_value' - `known_value') <= 1e-9) _n
    file close `checkf'
}
if "`stage'" == "q10" exit

* Q11 两类面板比较各自分母，随后回到商标层分组。
file open `statf' using "`out'/q11-firm.csv", write text
file write `statf' "sample,N,mean_value,median_value," ///
    "mean_output_pct,median_output_pct,zero_rate_pct" _n
gen double zero_rate = 100 * (tm_value_sum_real==0) ///
    if coverage == "complete"
gen byte positive = tm_value_sum_real > 0 & tm_value_sum_real < .
gen byte known = coverage == "complete"
forvalues sample=0/1 {
    local name = cond(`sample',"complete_positive","complete_all")
    local take "known & (`sample' == 0 | positive)"
    quietly summarize tm_value_sum_real if `take', detail
    file write `statf' "`name'," (r(N)) "," ///
        %24.16g (r(mean)) "," %24.16g (r(p50)) ","
    quietly summarize output_pct if `take', detail
    file write `statf' %24.16g (r(mean)) "," %24.16g (r(p50)) ","
    quietly summarize zero_rate if `take', meanonly
    file write `statf' %24.16g (r(mean)) _n
}
file close `statf'
use "`q9ok'", clear
collapse (count) N=tm_value_real (mean) mean_value=tm_value_real ///
    (median) median_value=tm_value_real, by(itu_publication)
export delimited using "`out'/q11-types.csv"
display "DGSS_CONSTRUCTED_COMPLETE"
