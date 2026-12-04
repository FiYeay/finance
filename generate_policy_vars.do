*==============================================================================
* 文件名：generate_policy_vars.do
*
* 功能：基于《第一批.txt》中 2015—2025 年八批"跨境电子商务综合试验区"（简称
*       综试区）名单，为上市公司面板数据生成政策试点（DID）变量：
*
*       Treat_c  = 政策组虚拟变量，城市 c 被批准设立综试区取值 1，否则 0
*       Post_ct  = 政策时点虚拟变量，仅试点城市在政策生效年份及以后取 1，否则 0
*       DID_ct   = Treat_c × Post_ct （可直接放入回归的交互项）
*
* 数据：  D:\cxdownload\上市公司 控制变量_剔除金融剔除ST或PT已缩尾(2).dta
*         变量：stkcd(证券代码) year(年份) 省份(所属省份) 所属城市(所属城市)
*         样本：59,241 个公司—年度观测，2001—2024 年，共 424 个城市取值
*
* 生效时点规则（按您的设定）：
*         上半年（1—6 月）获批 → 政策生效年份 = 获批当年
*         下半年（7—12 月）获批 → 政策生效年份 = 获批次年
*         逐批折算结果：第一批2015、第二批2016、第三批2019、第四批2020、
*                       第五批2020、第六批2022、第七批2023、第八批2025
*
* 匹配口径：
*         基准口径 Treat_c/Post_ct/DID_ct    —— 按"所属城市"原值精确匹配
*         稳健口径 Treat_c2/Post_ct2/DID_ct2 —— 进一步把数据中的县级市/县
*                                               并入其所属地级市（综试区覆盖
*                                               全市域），见第 4 节
*
* 环境：  Stata 15 及以上（本文件为 UTF-8 编码，Stata 14+ 可正常读写中文）
* 作者：  由 DSH 生成并于 2026-11-27 在 Stata 18 MP 上实测通过
*==============================================================================

version 16
clear all
set more off
set linesize 120
set varabbrev off

*------------------------------------------------------------------------------
* 0. 路径与变量名设置（换数据时只改这一节）
*------------------------------------------------------------------------------
global rawdata "D:\cxdownload\上市公司 控制变量_剔除金融剔除ST或PT已缩尾(2).dta"
global outdir  "D:\cxdownload"

local idv   stkcd        // 公司代码
local yearv year         // 年份
local provv 省份         // 省份（本文件不直接使用，便于核对）
local cityv 所属城市     // 城市（关键匹配变量）

capture mkdir "$outdir"
tempfile pilot cmap

*==============================================================================
* 1. 构建综试区试点城市名单（八批，181 个城市/地区）
*    citykey 为匹配键：已统一去掉"市"字后缀，与数据端处理方式一致
*    自治州/地区类：伊犁按数据原样写全称；大理、喀什、红河、德宏等按其
*    实际"市"名（数据中为大理市、喀什市）匹配
*==============================================================================
preserve
clear
input str40 citykey byte batch int policy_year
"杭州"                    1  2015
"天津"                    2  2016
"上海"                    2  2016
"重庆"                    2  2016
"合肥"                    2  2016
"郑州"                    2  2016
"广州"                    2  2016
"成都"                    2  2016
"大连"                    2  2016
"宁波"                    2  2016
"青岛"                    2  2016
"深圳"                    2  2016
"苏州"                    2  2016
"北京"                    3  2019
"呼和浩特"                3  2019
"沈阳"                    3  2019
"长春"                    3  2019
"哈尔滨"                  3  2019
"南京"                    3  2019
"南昌"                    3  2019
"武汉"                    3  2019
"长沙"                    3  2019
"南宁"                    3  2019
"海口"                    3  2019
"贵阳"                    3  2019
"昆明"                    3  2019
"西安"                    3  2019
"兰州"                    3  2019
"厦门"                    3  2019
"唐山"                    3  2019
"无锡"                    3  2019
"威海"                    3  2019
"珠海"                    3  2019
"东莞"                    3  2019
"义乌"                    3  2019
"石家庄"                  4  2020
"太原"                    4  2020
"赤峰"                    4  2020
"抚顺"                    4  2020
"珲春"                    4  2020
"绥芬河"                  4  2020
"徐州"                    4  2020
"南通"                    4  2020
"温州"                    4  2020
"绍兴"                    4  2020
"芜湖"                    4  2020
"福州"                    4  2020
"泉州"                    4  2020
"赣州"                    4  2020
"济南"                    4  2020
"烟台"                    4  2020
"洛阳"                    4  2020
"黄石"                    4  2020
"岳阳"                    4  2020
"汕头"                    4  2020
"佛山"                    4  2020
"泸州"                    4  2020
"海东"                    4  2020
"银川"                    4  2020
"雄安新区"                5  2020
"大同"                    5  2020
"满洲里"                  5  2020
"营口"                    5  2020
"盘锦"                    5  2020
"吉林"                    5  2020
"黑河"                    5  2020
"常州"                    5  2020
"连云港"                  5  2020
"淮安"                    5  2020
"盐城"                    5  2020
"宿迁"                    5  2020
"湖州"                    5  2020
"嘉兴"                    5  2020
"衢州"                    5  2020
"台州"                    5  2020
"丽水"                    5  2020
"安庆"                    5  2020
"漳州"                    5  2020
"莆田"                    5  2020
"龙岩"                    5  2020
"九江"                    5  2020
"东营"                    5  2020
"潍坊"                    5  2020
"临沂"                    5  2020
"南阳"                    5  2020
"宜昌"                    5  2020
"湘潭"                    5  2020
"郴州"                    5  2020
"梅州"                    5  2020
"惠州"                    5  2020
"中山"                    5  2020
"江门"                    5  2020
"湛江"                    5  2020
"茂名"                    5  2020
"肇庆"                    5  2020
"崇左"                    5  2020
"三亚"                    5  2020
"德阳"                    5  2020
"绵阳"                    5  2020
"遵义"                    5  2020
"德宏"                    5  2020
"延安"                    5  2020
"天水"                    5  2020
"西宁"                    5  2020
"乌鲁木齐"                5  2020
"鄂尔多斯"                6  2022
"扬州"                    6  2022
"镇江"                    6  2022
"泰州"                    6  2022
"金华"                    6  2022
"舟山"                    6  2022
"马鞍山"                  6  2022
"宣城"                    6  2022
"景德镇"                  6  2022
"上饶"                    6  2022
"淄博"                    6  2022
"日照"                    6  2022
"襄阳"                    6  2022
"韶关"                    6  2022
"汕尾"                    6  2022
"河源"                    6  2022
"阳江"                    6  2022
"清远"                    6  2022
"潮州"                    6  2022
"揭阳"                    6  2022
"云浮"                    6  2022
"南充"                    6  2022
"眉山"                    6  2022
"红河"                    6  2022
"宝鸡"                    6  2022
"喀什"                    6  2022
"阿拉山口"                6  2022
"廊坊"                    7  2023
"沧州"                    7  2023
"运城"                    7  2023
"包头"                    7  2023
"鞍山"                    7  2023
"延吉"                    7  2023
"同江"                    7  2023
"蚌埠"                    7  2023
"南平"                    7  2023
"宁德"                    7  2023
"萍乡"                    7  2023
"新余"                    7  2023
"宜春"                    7  2023
"吉安"                    7  2023
"枣庄"                    7  2023
"济宁"                    7  2023
"泰安"                    7  2023
"德州"                    7  2023
"聊城"                    7  2023
"滨州"                    7  2023
"菏泽"                    7  2023
"焦作"                    7  2023
"许昌"                    7  2023
"衡阳"                    7  2023
"株洲"                    7  2023
"柳州"                    7  2023
"贺州"                    7  2023
"宜宾"                    7  2023
"达州"                    7  2023
"铜仁"                    7  2023
"大理"                    7  2023
"拉萨"                    7  2023
"伊犁哈萨克自治州"        7  2023
"海南全岛"                8  2025
"秦皇岛"                  8  2025
"保定"                    8  2025
"二连浩特"                8  2025
"丹东"                    8  2025
"滁州"                    8  2025
"三明"                    8  2025
"开封"                    8  2025
"新乡"                    8  2025
"鄂州"                    8  2025
"邵阳"                    8  2025
"梧州"                    8  2025
"北海"                    8  2025
"防城港"                  8  2025
"广安"                    8  2025
"博尔塔拉"                8  2025
end

label variable batch        "综试区批次(1-8)"
label variable policy_year  "政策生效年份(上半年获批=当年,下半年=次年)"

* 名单自检
isid citykey
quietly count
di as txt "名单条目数 = " r(N) " （应为 181）"
tab batch
tab policy_year

save "`pilot'", replace
restore

*==============================================================================
* 2. 读入上市公司数据，生成城市匹配键
*==============================================================================
use "$rawdata", clear

di as txt _n "原始观测数 = " _N

* 城市匹配键：去空格 + 去掉末尾"市"字（"杭州市"→"杭州"）
gen str40 citykey = ustrtrim(`cityv')
replace citykey = ustrregexra(citykey, "市$", "")

label variable citykey "城市匹配键(已去'市'字)"

* 城市取值与名单的对照检查（未匹配城市不影响结果，仅作提示）
preserve
    keep citykey
    duplicates drop citykey, force
    tempfile dcity
    save "`dcity'"
restore

preserve
    use "`pilot'", clear
    merge 1:1 citykey using "`dcity'", keep(master match) gen(_mchk)
    di as txt _n "===== 名单中在样本数据里找不到对应城市的试点地区 ====="
    list citykey batch policy_year if _mchk == 1, noobs sepby(batch)
    quietly count if _mchk == 1
    di as txt "未匹配试点地区个数 = " r(N)
    quietly count if _mchk == 3
    di as txt "已匹配试点城市个数 = " r(N)
restore

*==============================================================================
* 3. 基准口径：按"所属城市"精确匹配生成 Treat_c / Post_ct / DID_ct
*==============================================================================
merge m:1 citykey using "`pilot'", keep(master match) ///
      keepusing(batch policy_year) generate(_mpilot)

di as txt _n "===== 合并结果（1=仅主表 2=仅名单 3=匹配上）====="
tab _mpilot

* Treat_c：政策组虚拟变量（城市层面，不随时间变化）
gen byte Treat_c = (_mpilot == 3)
label variable Treat_c "政策组: 城市c为综试区试点城市=1"

* 政策生效年份：非试点城市缺失
label variable policy_year "该城市政策生效年份(非试点城市为缺失)"

* Post_ct：政策时点虚拟变量
gen byte Post_ct = (Treat_c == 1 & !missing(policy_year) & `yearv' >= policy_year)
label variable Post_ct "政策时点: 试点城市进入实施期(生效年及以后)=1"

* DID 交互项
gen byte DID_ct = Treat_c * Post_ct
label variable DID_ct "Treat_c × Post_ct"

* 值标签
label define lb_policy 0 "否" 1 "是", replace
label values Treat_c Post_ct DID_ct lb_policy

* 清理
drop _mpilot

*==============================================================================
* 4. 稳健口径：把县级市/县并入所属地级市（综试区覆盖全市域）
*    例如"昆山市"隶属"苏州市"，苏州 2016 年获批，则昆山 2016 年起 Post=1
*    Treat_c2/Post_ct2/DID_ct2 用于稳健性检验；不改变基准变量
*==============================================================================
preserve
clear
input str40 cty str40 citykey
"江阴"      "无锡"
"宜兴"      "无锡"
"张家港"    "苏州"
"昆山"      "苏州"
"常熟"      "苏州"
"太仓"      "苏州"
"慈溪"      "宁波"
"余姚"      "宁波"
"奉化"      "宁波"
"诸暨"      "绍兴"
"上虞"      "绍兴"
"嵊州"      "绍兴"
"乐清"      "温州"
"瑞安"      "温州"
"海宁"      "嘉兴"
"桐乡"      "嘉兴"
"平湖"      "嘉兴"
"临海"      "台州"
"温岭"      "台州"
"玉环"      "台州"
"东阳"      "金华"
"永康"      "金华"
"兰溪"      "金华"
"义乌"      "金华"
"建德"      "杭州"
"临安"      "杭州"
"丹阳"      "镇江"
"扬中"      "镇江"
"句容"      "镇江"
"靖江"      "泰州"
"泰兴"      "泰州"
"兴化"      "泰州"
"如皋"      "南通"
"海门"      "南通"
"启东"      "南通"
"海安"      "南通"
"邳州"      "徐州"
"新沂"      "徐州"
"溧阳"      "常州"
"高邮"      "扬州"
"胶州"      "青岛"
"即墨"      "青岛"
"平度"      "青岛"
"龙口"      "烟台"
"莱州"      "烟台"
"招远"      "烟台"
"莱阳"      "烟台"
"荣成"      "威海"
"寿光"      "潍坊"
"诸城"      "潍坊"
"青州"      "潍坊"
"高密"      "潍坊"
"昌邑"      "潍坊"
"曲阜"      "济宁"
"邹城"      "济宁"
"滕州"      "枣庄"
"肥城"      "泰安"
"新泰"      "泰安"
"乐陵"      "德州"
"禹城"      "德州"
"长葛"      "许昌"
"巩义"      "郑州"
"新郑"      "郑州"
"孟州"      "焦作"
"偃师"      "洛阳"
"浏阳"      "长沙"
"宁乡"      "长沙"
"醴陵"      "株洲"
"宜城"      "襄阳"
"当阳"      "宜昌"
"枝江"      "宜昌"
"邵武"      "南平"
"福清"      "福州"
"长乐"      "福州"
"永安"      "三明"
"开平"      "江门"
"台山"      "江门"
"鹤山"      "江门"
"恩平"      "江门"
"四会"      "肇庆"
"兴宁"      "梅州"
"英德"      "清远"
"普宁"      "揭阳"
"阳春"      "阳江"
"海城"      "鞍山"
"瓦房店"    "大连"
"仁怀"      "遵义"
"明光"      "滁州"
"天长"      "滁州"
"潜山"      "安庆"
"宁国"      "宣城"
"巢湖"      "合肥"
"什邡"      "德阳"
"江油"      "绵阳"
"简阳"      "成都"
"邛崃"      "成都"
"崇州"      "成都"
"彭州"      "成都"
"都江堰"    "成都"
"丰城"      "宜春"
"乐平"      "景德镇"
"涿州"      "保定"
"高碑店"    "保定"
"三河"      "廊坊"
"安宁"      "昆明"
"晋江"      "泉州"
"南安"      "泉州"
"江山"      "衢州"
"澄迈县"    "海南全岛"
"昌江黎族自治县" "海南全岛"
end

merge m:1 citykey using "`pilot'", keep(master match) generate(_mp)
keep if _mp == 3
gen int pref_year = policy_year
keep citykey cty pref_year
rename citykey pref
rename cty citykey
isid citykey
tempfile cmap
save "`cmap'", replace
restore

merge m:1 citykey using "`cmap'", keep(master match) generate(_mc)

* 政策年份 = min(本市自身获批年份, 所属地级市获批年份)；县级市/县用后者补齐
gen int policy_year2 = policy_year
replace policy_year2 = pref_year if missing(policy_year2) & !missing(pref_year)
replace policy_year2 = min(policy_year, pref_year) ///
        if !missing(policy_year) & !missing(pref_year)

gen byte Treat_c2 = !missing(policy_year2)
gen byte Post_ct2  = (Treat_c2 == 1 & `yearv' >= policy_year2)
gen byte DID_ct2   = Treat_c2 * Post_ct2

label variable policy_year2 "政策生效年份(县级市并入地级市口径)"
label variable Treat_c2 "政策组(县级市并入地级市)"
label variable Post_ct2  "政策时点(县级市并入地级市)"
label variable DID_ct2   "Treat_c2 × Post_ct2"
label values Treat_c2 Post_ct2 DID_ct2 lb_policy

rename pref_year 并入地级市年份
label variable 并入地级市年份 "县级市所属地级市获批年份"
rename pref 所属地级市
label variable 所属地级市 "县级市所属地级市(匹配用,其余为缺失)"
drop _mc

*==============================================================================
* 5. 结果校验
*==============================================================================
di as txt _n(2) "================= 5.1 变量分布 ================="
tab Treat_c
tab Post_ct
tab DID_ct

di as txt _n "================= 5.2 分年度：处理组城市中已进入实施期的比例 ================="
tab `yearv' Post_ct if Treat_c == 1, row

di as txt _n "================= 5.3 处理组城市数（按生效年份） ================="
preserve
    egen tagcity = tag(citykey)
    tab policy_year if tagcity & Treat_c == 1
    tab policy_year2 if tagcity & Treat_c2 == 1
    quietly count if tagcity
    di as txt "样本内城市数 = " r(N)
    quietly count if tagcity & Treat_c == 1
    di as txt "基准口径处理组城市数 = " r(N)
    quietly count if tagcity & Treat_c2 == 1
    di as txt "稳健口径处理组城市数 = " r(N)
restore

di as txt _n "================= 5.4 两套口径的差异 ================="
tab Treat_c Treat_c2, cell nofreq
count if Treat_c == 0 & Treat_c2 == 1
di as txt "  基准口径为对照、稳健口径为处理 的观测数 = " r(N)
preserve
    egen byte _t2 = tag(citykey)
    di as txt "  仅稳健口径被认定为试点的县级市/县："
    levelsof citykey if _t2 & Treat_c2 == 1 & Treat_c == 0, clean local(cc)
    quietly count if _t2 & Treat_c2 == 1 & Treat_c == 0
    di as txt "  个数 = " r(N)
restore

di as txt _n "================= 5.5 逻辑一致性检查（应全部为 0） ================="
count if Post_ct == 1 & Treat_c == 0
di as txt "  Post=1 但 Treat=0 的观测数 = " r(N)
count if Post_ct == 1 & `yearv' < policy_year
di as txt "  Post=1 但年份早于生效年 的观测数 = " r(N)
count if Treat_c == 1 & missing(policy_year)
di as txt "  Treat=1 但政策年份缺失 的观测数 = " r(N)

di as txt _n "================= 5.6 面板结构检查 ================="
capture isid `idv' `yearv'
if _rc {
    di as err "警告：stkcd-year 不唯一"
}
* 是否有公司在样本期内变更注册城市（会导致 Treat 在城市间跳变）
bysort `idv' (citykey): gen byte _chg = (citykey[1] != citykey[_N])
quietly count if _chg == 1
di as txt "  样本期内注册城市发生变更的公司数 = " r(N)
drop _chg

di as txt _n "================= 5.7 抽查：典型城市 ================="
egen tag2 = tag(citykey)
gen byte _spot = tag2 & ustrregexm(citykey, "^(杭州|苏州|义乌|金华|昆山|乌鲁木齐|喀什|保定|东莞|开曼群岛)$")
list citykey `provv' Treat_c policy_year Treat_c2 policy_year2 ///
     if _spot == 1, noobs abbrev(12) sepby(`provv')
drop tag2 _spot

*==============================================================================
* 6. 整理变量顺序、保存
*==============================================================================
order `idv' `yearv' `provv' `cityv' citykey Treat_c Post_ct DID_ct ///
      policy_year batch Treat_c2 Post_ct2 DID_ct2 policy_year2 ///
      并入地级市年份 所属地级市
label data "上市公司控制变量 + 跨境电商综试区DID政策变量"
compress

save "$outdir\上市公司_控制变量_含综试区DID.dta", replace
di as txt _n "已保存：" "$outdir\上市公司_控制变量_含综试区DID.dta"

* 名单留档，便于论文附录或复核
preserve
    use "`pilot'", clear
    export delimited using "$outdir\综试区试点城市名单.csv", replace
restore

* 说明：本样本年份为 2001—2024，第八批（2025 年生效）的试点城市在样本期内
*       Post 恒为 0，它们在 DID 中实际只起"从未处理组"的作用。若研究窗口取
*       2011—2023，可放心保留；若担心污染，可加 if year<=2023 或剔除第八批城市。

*==============================================================================
* 7. 回归示例（取消注释即可使用；被解释变量 y 请自行替换）
*==============================================================================
* xtset stkcd year
* 基准 DID（双向固定效应）：
* reghdfe y DID_ct, absorb(stkcd year) vce(cluster citykey)
*
* 注意：综试区分八批、时点交错（staggered adoption），TWFE 估计量在异质性
* 处理效应下可能有偏。建议同时报告：
*   - 事件研究（动态效应）：reghdfe y L(4/4).DID_ct, absorb(stkcd year) ...
*   - Sun & Abraham (2021)：eventstudyinteract / ssc install eventstudyinteract
*   - Callaway & Sant'Anna (2021)：csdid / ssc install csdid
*   - Borusyak et al. (2024)：did_imputation / ssc install did_imputation
*   - 由于 Post_ct 在各批城市同时点跳变，可做"随机化推断"安慰剂检验
*
* 稳健性：把 DID_ct 换成 DID_ct2（县级市并入地级市）重跑
*==============================================================================
* 结束
