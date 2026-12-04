*==============================================================================
* 文件名：plot_policy_trend.do
* 功能  ：基于已生成的综试区政策变量，绘制折线图
*   图1  综试区试点城市的批次扩张：当年新增 + 累计（按政策生效年份）
*   图2  样本结构：处理组 / 对照组 公司—年度观测数
*   图3  处理组中进入政策实施期（Post=1）的比例
* 输出  ：D:\cxdownload\figs\*.png（300dpi）、*.pdf（矢量，可直接投稿）
*==============================================================================
clear all
set more off
set linesize 120

graph set window fontface "Microsoft YaHei"

global dta "D:\cxdownload\上市公司_控制变量_含综试区DID.dta"
global fig "D:\cxdownload\figs"
capture mkdir "$fig"

*==============================================================================
* 图1：试点城市按生效年份的扩张
*==============================================================================
preserve
    use "$dta", clear
    keep if Treat_c == 1
    egen byte _t = tag(citykey)
    keep if _t
    keep citykey policy_year
    gen int year = policy_year
    collapse (count) add = policy_year, by(year)
    tempfile addyr
    save "`addyr'", replace

    clear
    set obs 16
    gen int year = 2010 + _n          // 2011—2026
    merge 1:1 year using "`addyr'", nogenerate
    replace add = 0 if missing(add)
    sort year
    gen int cum = sum(add)
    drop if year > 2025

    label define yr 2015 "2015" 2016 "2016" 2019 "2019" 2020 "2020" ///
                     2022 "2022" 2023 "2023" 2025 "2025"
    label values year yr

    twoway (line cum year, lcolor(navy) lwidth(medthick)) ///
           (line add year, lcolor(cranberry) lwidth(medthick) ///
                lpattern(dash)), ///
        ytitle("城市数（个）", size(small)) ///
        xtitle("政策生效年份") ///
        xlabel(2011(2)2025, angle(45) labsize(vsmall)) ///
        ylabel(0(30)180, angle(0) labsize(vsmall)) ///
        legend(order(1 "累计试点城市" 2 "当年新增") rows(1) size(small) ///
               region(lcolor(none))) ///
        title("图1  跨境电商综试区试点城市的批次扩张", size(medium)) ///
        note("注：政策生效年份按“上半年获批当年、下半年获批次年”折算；图中为样本内 165 个试点城市。", ///
             size(vsmall)) ///
        graphregion(color(white)) plotregion(color(white)) ///
        scheme(s1color)
    graph export "$fig\图1_试点城市扩张.png", width(2400) replace
    graph export "$fig\图1_试点城市扩张.pdf", replace
restore

*==============================================================================
* 图2：处理组 / 对照组 观测数逐年变化
*==============================================================================
preserve
    use "$dta", clear
    collapse (count) N = stkcd, by(year Treat_c)
    reshape wide N, i(year) j(Treat_c)
    rename N0 N_control
    rename N1 N_treat

    twoway (line N_treat year, lcolor(navy) lwidth(medthick)) ///
           (line N_control year, lcolor(gs7) lwidth(medthick) lpattern(dash)), ///
        ytitle("公司—年度观测数（个）") ///
        xtitle("年份") ///
        xlabel(2001 2003 2005 2007 2009 2011 2013 2015 2017 2019 2021 2023, angle(45) labsize(vsmall)) ///
        xscale(range(2001 2024)) ///
        ylabel(, angle(0) labsize(vsmall) format(%9.0fc)) ///
        legend(order(1 "处理组（综试区城市）" 2 "对照组（非综试区城市）") ///
               rows(1) size(small) region(lcolor(none))) ///
        title("图2  处理组与对照组的样本规模", size(medium)) ///
        graphregion(color(white)) plotregion(color(white)) ///
        scheme(s1color)
    graph export "$fig\图2_分组样本量.png", width(2400) replace
    graph export "$fig\图2_分组样本量.pdf", replace
restore

*==============================================================================
* 图3：处理组中已进入政策实施期的比例
*==============================================================================
preserve
    use "$dta", clear
    keep if Treat_c == 1
    collapse (mean) share = Post_ct (count) N = stkcd, by(year)

    twoway (line share year, lcolor(navy) lwidth(medthick)) ///
           (scatter share year, mcolor(navy) msize(small)), ///
        ytitle("处理组中 Post=1 的比例") ///
        xtitle("年份") ///
        xlabel(2001 2003 2005 2007 2009 2011 2013 2015 2017 2019 2021 2023, angle(45) labsize(vsmall)) ///
        xscale(range(2001 2024)) ///
        ylabel(0(0.2)1, angle(0) labsize(vsmall) format(%3.1f)) ///
        yline(0.5, lcolor(gs10) lpattern(dot)) ///
        legend(off) ///
        title("图3  综试区政策在样本中的推进节奏", size(medium)) ///
        note("注：Post=1 表示该城市已进入政策实施期。", size(vsmall)) ///
        graphregion(color(white)) plotregion(color(white)) ///
        scheme(s1color)
    graph export "$fig\图3_政策推进节奏.png", width(2400) replace
    graph export "$fig\图3_政策推进节奏.pdf", replace
restore

di as txt _n "图形已输出到：" "$fig"

