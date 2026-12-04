# -*- coding: utf-8 -*-
import pandas as pd, numpy as np
for f in [r'F:\12月27日\123\finance\ESG合集\ESG合集\Wind ESG\WindESG评级2018-2025年.dta',
          r'F:\12月27日\123\finance\ESG合集\ESG合集\和讯网\和讯ESG.dta',
          r'F:\12月27日\123\finance\ESG合集\ESG合集\CNRDS ESG\上市公司ESG评级CNRDS.dta',
          r'F:\12月27日\123\finance\ESG合集\ESG合集\富时罗素ESG\富时罗素ESG.dta',
          r'F:\12月27日\123\finance\ESG合集\ESG合集\MSCI-ESG评级\MSCI ESG评级数据.dta']:
    print('=' * 20, f.split('\\')[-1])
    try:
        d = pd.read_stata(f, convert_categoricals=False)
        print(d.shape)
        print(d.columns.tolist())
        print(d.head(3).to_string()[:1500])
    except Exception as ex:
        print('ERR', ex)