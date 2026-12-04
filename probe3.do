clear all
set more off
use "D:\cxdownload\上市公司 控制变量_剔除金融剔除ST或PT已缩尾(2).dta", clear

di "=== DISTINCT CITY COUNT ==="
quietly levelsof 所属城市
di "num cities = " r(levels)
egen tag_city = tag(所属城市)
quietly count if tag_city
di "tagged = " r(N)

di "=== CITY FREQ ==="
tab 所属城市, sort missing
