# -*- coding: utf-8 -*-
"""make_transcript.py —— 把 DSH 会话日志转成可读的 Markdown 对话记录"""
import json, os, sys, re
from datetime import datetime, timezone, timedelta

BASE = r'F:\12月27日\123\finance\thesis'
SRC = os.path.join(BASE, 'data', 'session.jsonl')
DST = os.path.join(BASE, 'conversation', '对话记录.md')
os.makedirs(os.path.dirname(DST), exist_ok=True)

TZ = timezone(timedelta(hours=8))
events = [json.loads(l) for l in open(SRC, encoding='utf-8') if l.strip()]

out = []
out.append('# 对话记录：毕业论文《ESG表现对企业风险承担的影响研究》\n')
out.append('> 本文件由 DeepSeek Harness 会话日志自动导出，记录了完成该论文的完整对话过程。\n')
out.append('> 时间均为北京时间（UTC+8）。工具调用以列表形式保留，工具返回结果从略。\n')

n_user = n_asst = n_tool = 0
cur_turn = None
for ev in events:
    t = ev.get('type')
    ts = ev.get('time')
    when = datetime.fromtimestamp(ts / 1000, TZ).strftime('%H:%M:%S') if ts else ''
    if t == 'user/message':
        texts = [c.get('text', '') for c in ev['data'].get('content', []) if c.get('type') == 'text']
        txt = '\n'.join(texts).strip()
        # 去掉 <system-reminder> 环境提示块
        txt = re.sub(r'<system-reminder>.*?</system-reminder>', '', txt, flags=re.S).strip()
        if not txt:
            continue
        # 跳过运行时注入的元信息（时间采样、时区等）
        if txt.startswith('Time sampled') or ('Browser time zone for this request' in txt and len(txt) < 800):
            continue
        # 跳过系统注入的审批策略通知
        if 'approval policy' in txt and len(txt) < 200:
            out.append(f'\n> ⚙️ *（系统通知，{when}）{txt}*\n')
            continue
        n_user += 1
        out.append(f'\n\n---\n\n## 👤 用户（{when}）\n\n{txt}\n')
    elif t == 'assistant/message':
        msg = ev['data'].get('message', {})
        content = msg.get('content', [])
        texts = [c.get('text', '') for c in content if c.get('type') == 'text']
        reasons = [c.get('text', '') for c in content if c.get('type') == 'reasoning']
        txt = '\n'.join(texts).strip()
        rs = '\n'.join(reasons).strip()
        if not txt and not rs:
            continue
        n_asst += 1
        out.append(f'\n### 🤖 助手（{when}）\n')
        if txt:
            out.append(txt + '\n')
        if rs:
            short = rs if len(rs) <= 3000 else rs[:3000] + '\n……（思考过程已截断）'
            out.append('\n<details>\n<summary>思考过程</summary>\n\n' + short + '\n\n</details>\n')
    elif t == 'tool/call':
        d = ev['data']
        name = d.get('name', '')
        args = d.get('arguments', '')
        if isinstance(args, str):
            a = args.replace('\n', ' ')
            if len(a) > 220:
                a = a[:220] + '…'
        else:
            a = str(args)[:220]
        n_tool += 1
        out.append(f'- 🔧 `{name}` {a}\n')
    elif t == 'turn/start':
        out.append('\n')
    elif t == 'turn/end':
        out.append('\n')

out.append(f'\n\n---\n\n**统计**：用户消息 {n_user} 条，助手回复 {n_asst} 条，工具调用 {n_tool} 次。\n')
text = ''.join(out)
open(DST, 'w', encoding='utf-8').write(text)
print('saved', DST, len(text), 'chars')
print('user', n_user, 'assistant', n_asst, 'tool', n_tool)