* 课堂工作稿。先运行 do start.do check，再按题意填四个选择。
version 16.0
args stage data out checkpoint
if "`stage'" == "" local stage "check"
if "`data'" == "" local data "."
if "`out'" == "" local out "../results"

local event_date ""  // TODO 1: earliest / registration
local panel_base ""  // TODO 2: panel / matches
local unknown ""     // TODO 3: missing / zero
local denom ""       // TODO 4: sample / all_keys

do "`data'/lab.do" "`data'" "`out'" "`stage'" ///
    "`event_date'" "`panel_base'" "`unknown'" "`denom'" "`checkpoint'"
