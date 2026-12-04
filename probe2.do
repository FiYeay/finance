clear all
set more off
use "D:\cxdownload\上市公司 控制变量_剔除金融剔除ST或PT已缩尾(2).dta", clear

di "=== VERSION ==="
di c(stata_version)
di "=== N ==="
count
di "=== VARLIST ==="
ds
di "=== DESCRIBE ==="
describe, fullnames
di "=== YEAR RANGE ==="
summarize year
di "=== PROVINCE VALUES ==="
levelsof 省份, local(p)
di "PROV: `p'"
di "=== CITY VAR NAME TEST ==="
capture confirm variable 城市名称
di "confirm 城市名称 rc = " _rc
capture confirm variable 城市
di "confirm 城市 rc = " _rc
