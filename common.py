# -*- coding: utf-8 -*-
"""所有回归脚本共用的变量组定义"""
CORE = ['Size', 'Lev', 'Growth', 'Cashflow', 'Board', 'Indep', 'Dual',
        'Top1', 'TobinQ', 'FIXED', 'ATO']
EXT = ['Size', 'Lev', 'Growth', 'Cashflow', 'Board', 'Indep', 'Dual',
       'Top1', 'Balance1', 'TobinQ', 'FIXED', 'ATO', 'INST', 'Mshare', 'Big4']

LABELS = {
    'DID': 'Treat×Post', 'Size': '企业规模', 'Lev': '资产负债率', 'ROA': '总资产收益率',
    'ROE': '净资产收益率', 'Growth': '营收增长率', 'Cashflow': '现金流比率',
    'Board': '董事会规模', 'Indep': '独立董事比例', 'Dual': '两职合一',
    'Top1': '第一大股东持股', 'Balance1': '股权制衡度', 'TobinQ': '托宾Q',
    'FIXED': '固定资产占比', 'ATO': '总资产周转率', 'INST': '机构持股比例',
    'Mshare': '管理层持股', 'Big4': '四大审计', 'Mfee_w': '管理费用率',
    'AgC1_1': '第一类代理成本', 'AgC2': '第二类代理成本',
}