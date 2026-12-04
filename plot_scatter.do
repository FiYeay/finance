*==============================================================================
* 文件名：plot_scatter.do
* 功能  ：城市层面散点图——试点城市规模 vs 政策生效年份
*   图4  各县市的公司—年度观测数（对数）与政策生效年份的散点，按批次着色，
*         叠加拟合线，用于检验试点选择是否与城市规模（上市公司数量）相关
*   图5  同上，但改用 2024 年截面：该城市上市公司家数
* 输出  ：D:\cxdownload\figs\*.png（300dpi）、*.pdf（矢量）
*==============================================================================
clear all
set more off
set linesize 120
graph set window fontface "Microsoft YaHei"

global dta "D:\cxdownload\上市公司_控制变量_含综试区DID.dta"
global fig "D:\cxdownload\figs"
capture mkdir "$fig"

*==============================================================================
* 图4：城市观测数（对数） vs 政策生效年份
*==============================================================================
preserve
    use "$dta", clear
    keep if Treat_c == 1

    * 城市层面汇总：观测数、公司数、首批年份
    collapse (count) obs = stkcd (count) firms = stkcd ///
             (min) first_year = year, by(citykey batch policy_year)
    gen lng_obs = log(obs)

    * 批次标注
    tostring batch, gen(batchs) format(%1.0f)
    replace batchs = "第" + batchs + "批"

    quietly summarize obs
    di as txt "城市数 = " r(N) "  观测数 min/max = " r(min) "/" r(max)
    quietly correlate lng_obs policy_year
    di as txt "  相关系数 corr(log观测数, 生效年份) = " %6.3f r(rho)

    * 去掉取对数后的极端城市（北上深）以便看清主体，同时保留全部
    quietly summarize lng_obs, detail
    local p95 = r(p95)

    twoway ///
        (scatter lng_obs policy_year if lng_obs <= `p95', ///
                mcolor(navy) msymbol(O) msize(medium) mlwidth(none)) ///
        (scatter lng_obs policy_year if lng_obs > `p95', ///
                mcolor(cranberry) msymbol(D) msize(medium)) ///
        (lfit lng_obs policy_year, lcolor(gs6) lwidth(medthick)), ///
        ytitle("该城市公司—年度观测数（对数）") ///
        xtitle("政策生效年份") ///
        xlabel(2015 2016 2019 2020 2022 2023 2025, angle(0) labsize(small)) ///
        ylabel(, angle(0) labsize(small)) ///
        legend(order(1 "试点城市" 2 "观测数最多的城市（P95 以上）" ///
                     3 "线性拟合") rows(1) size(vsmall) region(lcolor(none))) ///
        title("图4  试点城市规模与政策生效年份", size(medium)) ///
        note("注：每个点为样本内 165 个试点城市之一；纵轴取对数以压缩右偏。" + ///
             "拟合线向下倾斜说明越晚获批的城市规模越小。", size(vsmall)) ///
        graphregion(color(white)) plotregion(color(white)) ///
        scheme(s1color)
    graph export "$fig\图4_试点城市规模散点.png", width(2400) replace
    graph export "$fig\图4_试点城市规模散点.pdf", replace

    * 分批次均值，辅助解读
    tabstat lng_obs obs, by(batch) statistics(mean p50 min max n) format(%9.2f)
restore

*==============================================================================
* 图5：2024 年截面——城市上市公司家数 vs 政策生效年份
*==============================================================================
preserve
    use "$dta", clear
    keep if year == 2024 & Treat_c == 1
    collapse (count) firms = stkcd, by(citykey policy_year)
    gen lng_firms = log(firms)
    quietly correlate lng_firms policy_year
    di as txt _n "  2024 截面 corr(log公司数, 生效年份) = " %6.3f r(rho)
    quietly count
    di as txt "  2024 年有观测的试点城市数 = " r(N)

    twoway ///
        (scatter lng_firms policy_year, ///
                mcolor(navy) msymbol(O) msize(medium)) ///
        (lfit lng_firms policy_year, lcolor(gs6) lwidth(medthick)), ///
        ytitle("2024 年该城市上市公司家数（对数）") ///
        xtitle("政策生效年份") ///
        xlabel(2015 2016 2019 2020 2022 2023, angle(0) labsize(small)) ///
        ylabel(, angle(0) labsize(small)) ///
        legend(off) ///
        title("图5  2024 年截面：试点城市上市公司家数与生效年份", size(medium)) ///
        note("注：第八批（2025 年生效）在 2024 年截面中无观测。" + ///
             "横轴为政策生效年份，拟合线斜率反映早期与晚期试点城市的规模差异。", ///
             size(vsmall)) ///
        graphregion(color(white)) plotregion(color(white)) ///
        scheme(s1color)
    graph export "$fig\图5_截面规模散点.png", width(2400) replace
    graph export "$fig\图5_截面规模散点.pdf", replace
restore

di as txt _n "图形已输出到：" "$fig"
