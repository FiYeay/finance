* ================================================================
* 我国上市银行盈利能力影响因素研究——Stata实践代码
* 数据文件：bank_panel.xlsx（20家上市银行 2017—2024 年，N=160）
* 说明：外部命令 winsor2 需联网安装（ssc install winsor2）
* ================================================================
clear all
set more off
capture log close
log using "stata_practice.log", replace

* ---------- 0 数据准备 ----------
import excel "bank_panel.xlsx", firstrow clear
describe
* 设定面板结构：bank为银行代码，year为年份
xtset bank year
xtdescribe
* 缺失与异常值检查
misstable summarize roa roe npl car prov ldr size nim gdp m2
* 全部连续变量按1%和99%分位缩尾（净息差有2个缺失）
winsor2 roa roe npl car prov ldr size nim gdp m2, cuts(1 99) replace

* ---------- 1 描述性统计 ----------
summarize roa roe npl car prov ldr size nim gdp m2, detail
* 分类型、分年度均值（用于图4、图5）
tabstat roa roe npl car prov ldr nim, by(type) stat(mean)
tabstat roa npl, by(year) stat(mean)

* ---------- 2 相关性分析 ----------
* 各因素与ROA的Pearson相关系数及显著性
pwcorr roa prov nim ldr npl car gdp size m2, sig star(0.05)
* 回归前诊断：方差膨胀因子
reg roa npl car prov ldr size gdp m2
estat vif

* ---------- 3 基准回归：混合OLS / FE / RE / 双向FE ----------
* (1) 混合OLS
reg roa npl car prov ldr size gdp m2, vce(cluster bank)
est store m_ols
* (2) 个体固定效应
xtreg roa npl car prov ldr size gdp m2, fe vce(cluster bank)
est store m_fe
* (3) 随机效应
xtreg roa npl car prov ldr size gdp m2, re vce(cluster bank)
est store m_re
* (4) 双向固定效应（控制年份）
xtreg roa npl car prov ldr size gdp m2 i.year, fe vce(cluster bank)
est store m_fe_yr

* ---------- 4 模型选择：Hausman检验 ----------
xtreg roa npl car prov ldr size gdp m2, fe
estimates store fe_est
xtreg roa npl car prov ldr size gdp m2, re
estimates store re_est
hausman fe_est re_est

* ---------- 5 回归结果输出 ----------
esttab m_ols m_fe m_re m_fe_yr using "baseline.rtf", replace ///
    b(%9.4f) se(%9.4f) star(* 0.10 ** 0.05 *** 0.01) ///
    stats(N r2) indicate("年份固定效应=*.year")

* ---------- 6 稳健性检验：替换被解释变量为ROE ----------
xtreg roe npl car prov ldr size gdp m2, re vce(cluster bank)
est store m_roe_re
xtreg roe npl car prov ldr size gdp m2 i.year, fe vce(cluster bank)
est store m_roe_feyr
esttab m_roe_re m_roe_feyr using "robust_roe.rtf", replace ///
    b(%9.4f) se(%9.4f) star(* 0.10 ** 0.05 *** 0.01) ///
    stats(N r2) indicate("年份固定效应=*.year")

log close