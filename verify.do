clear all
set more off
use "D:\cxdownload\上市公司_控制变量_含综试区DID.dta", clear

di _n "=== 校验1: Post 首次为 1 的年份 vs policy_year（城市层面） ==="
egen byte _tc = tag(citykey)
bysort citykey: egen minpost = min(cond(Post_ct==1, year, .))
gen byte err1 = !missing(minpost) & minpost != policy_year
count if err1 & _tc
di "  不一致的城市数 = " r(N)
list citykey policy_year minpost if err1 & _tc, noobs clean
* 说明：若某城市在样本中最早年份晚于政策年，minpost 会大于 policy_year，属正常

di _n "=== 校验2: 杭州 逐年 Post ==="
tab year Post_ct if citykey=="杭州", cell nofreq

di _n "=== 校验3: 昆山 前 6 条 ==="
list stkcd year Treat_c Post_ct Treat_c2 Post_ct2 policy_year2 if citykey=="昆山", noobs clean

di _n "=== 校验4: 各批次城市数 ==="
tab batch if _tc, missing

di _n "=== 校验5: DID_ct 与 Treat*Post 一致性 ==="
count if DID_ct != Treat_c*Post_ct
di "  不一致 = " r(N)

di _n "=== 校验6: 是否缺失 ==="
misstable summarize Treat_c Post_ct DID_ct policy_year batch

di _n "=== 校验7: 处理组/对照组规模 ==="
tab Treat_c, missing
tab Post_ct, missing
