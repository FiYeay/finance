clear all
set more off
capture log close
log using "probe1.log", replace text

use "D:\cxdownload\上市公司 控制变量_剔除金融剔除ST或PT已缩尾(2).dta", clear

di "=== VERSION ==="
di c(stata_version) " / " c(version)
di "=== N ==="
count
di "=== VARLIST ==="
ds
di "=== DESCRIBE ==="
describe, fullnames

log close
