"""Offline dashboard HTML; all data is escaped before insertion."""
from html import escape

def e(value):
    return escape(str(value), quote=True)

def size(n):
    if n is None:
        return "未知"
    for unit, divisor in (("GiB", 1024**3), ("MiB", 1024**2), ("KiB", 1024)):
        if n >= divisor:
            return "%.1f %s" % (n / divisor, unit)
    return "%s B" % n

CSS = """
:root{font-family:Inter,system-ui,-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;background:#f5f7fb;color:#17263b;font-size:14px}
*{box-sizing:border-box}body{margin:0}a{color:inherit;text-decoration:none}button,input,select{font:inherit}
.layout{display:grid;grid-template-columns:228px minmax(0,1fr);min-height:100vh}.sidebar{background:#fff;border-right:1px solid #e3e9f1;padding:30px 18px;position:sticky;top:0;height:100vh;display:flex;flex-direction:column}
.brand{display:flex;align-items:center;gap:11px;font-weight:750;font-size:15px;line-height:1.3;padding:0 8px 32px}.logo{display:grid;place-items:center;background:#2563eb;color:white;font-size:19px;font-weight:700;width:40px;height:40px;border-radius:12px;flex:none}.brand small{display:block;font-weight:500;color:#728095;font-size:11px;margin-top:3px}
.nav{display:grid;gap:6px}.nav a{display:flex;align-items:center;gap:10px;padding:12px 13px;border-radius:8px;color:#53647b;font-weight:600}.nav a:hover,.nav a:focus-visible{background:#eef4ff;color:#245bc1}.nav .dot{width:7px;height:7px;border:1.5px solid currentColor;border-radius:50%;display:inline-block}
.sidebar .bottom{margin-top:auto;border-top:1px solid #e6ebf2;padding:18px 8px;color:#64748b;font-size:12px;line-height:1.65}
main{padding:32px 32px 56px;max-width:1580px;width:100%;margin:auto;min-width:0}header{display:flex;align-items:flex-start;justify-content:space-between;gap:20px;margin-bottom:22px}
h1{font-size:27px;margin:0 0 7px;letter-spacing:-.5px}h2{font-size:17px;margin:0}h3{font-size:14px;margin:0}p{margin:0;color:#65768b;line-height:1.65}.timestamp{font-size:12px;color:#748397;line-height:1.5;text-align:right;white-space:nowrap}
.banner{border:1px solid #dce6f8;background:#edf4ff;color:#375786;padding:12px 15px;border-radius:10px;margin:0 0 20px;font-size:12px;line-height:1.6}
.grid4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:0 0 19px}.metric,.panel{background:#fff;border:1px solid #e1e7f0;border-radius:12px;box-shadow:0 2px 7px #18324c05}
.metric{padding:19px 20px;min-height:118px}.metric .label{font-size:13px;color:#64748b;font-weight:600}.metric .num{font-size:29px;font-weight:750;margin:10px 0 4px;letter-spacing:-.8px;overflow-wrap:anywhere}.metric .sub{font-size:12px;color:#728096}
.columns{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px}.panel{margin-bottom:16px;min-width:0;overflow:hidden;scroll-margin-top:20px}.columns .panel{margin:0}
.panel-head{display:flex;justify-content:space-between;align-items:center;gap:12px;border-bottom:1px solid #edf0f6;padding:18px 20px}.panel-head small{color:#748397;font-size:12px}.panel-body{padding:18px 20px}
.bar-row{display:grid;grid-template-columns:86px 1fr 28px;align-items:center;gap:10px;margin:15px 0;color:#53647a;font-size:12px}.bar-bg{height:9px;border-radius:10px;background:#ecf0f6;overflow:hidden}.bar{height:100%;border-radius:10px;background:#3475e7}.count{text-align:right;font-weight:650}
.storage-row{margin-bottom:24px}.storage-row:last-child{margin-bottom:0}.storage-title{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:7px;font-weight:650}.storage-title span:last-child{font-weight:500;color:#556a80}.storage-row small{color:#78869a;display:block;margin-top:8px}.over{background:#d97706}
.table-wrap{overflow:auto;max-height:400px}table{width:100%;border-collapse:collapse;text-align:left;font-size:13px}td,th{padding:12px 16px;vertical-align:top;border-bottom:1px solid #eef1f5;overflow-wrap:anywhere;line-height:1.45}th{font-size:12px;color:#65758a;font-weight:650;background:#f8fafc;position:sticky;top:0;white-space:nowrap}td:first-child,th:first-child{padding-left:20px}tr:last-child td{border-bottom:0}tbody tr:hover{background:#f9fbff}.chip{display:inline-block;font-size:11px;border-radius:999px;font-weight:650;background:#eff3f8;color:#607286;padding:4px 9px;white-space:nowrap}.good{color:#087a55;background:#e4f7ef}.warn{color:#a75b07;background:#fff3db}.bad{color:#b53945;background:#fdecef}.info{color:#225abe;background:#e8f0ff}.muted{color:#697c91}
.controls{display:flex;gap:8px;align-items:center;flex-wrap:wrap}input,select{border:1px solid #dce3ed;border-radius:7px;padding:8px 10px;color:#22334b;background:white;min-width:0}input:focus,select:focus{outline:2px solid #9dbaf2;outline-offset:1px}input{width:190px}.empty{padding:24px 20px;color:#72849a;text-align:center}.footer{font-size:12px;color:#718096;margin:20px 0;text-align:center;line-height:1.7}
@media(max-width:1100px){.grid4{grid-template-columns:repeat(2,minmax(0,1fr))}.layout{grid-template-columns:190px minmax(0,1fr)}main{padding:24px 20px}.sidebar{padding:24px 12px}}
@media(max-width:760px){.layout{display:block}.sidebar{position:static;height:auto;display:block;padding:14px 15px}.brand{padding:0 0 12px}.nav{display:flex;overflow:auto;gap:3px}.nav a{white-space:nowrap;padding:9px 11px}.sidebar .bottom{display:none}main{padding:20px 14px}header{display:block}.timestamp{text-align:left;margin-top:7px;white-space:normal}.columns{grid-template-columns:1fr}.grid4{gap:9px}.metric{padding:14px}.metric .num{font-size:23px}.panel-head{flex-wrap:wrap}.controls{width:100%}input{flex:1;min-width:120px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}
"""
SCRIPT = """
(() => {
 const query=document.getElementById('task-search'), status=document.getElementById('task-status'),
 rows=Array.from(document.querySelectorAll('#task-rows tr[data-status]')), count=document.getElementById('task-visible');
 function filter(){const q=query.value.trim().toLowerCase(), s=status.value;let n=0;
 rows.forEach(row=>{const ok=(!q||row.textContent.toLowerCase().includes(q))&&(!s||row.dataset.status===s);
 row.hidden=!ok;if(ok)n++}); count.textContent=n+' 条显示';}
 query.addEventListener('input',filter);status.addEventListener('change',filter);filter();
})();
"""

def chip(label, variant=""):
    return '<span class="chip '+e(variant)+'">'+e(label)+'</span>'

def table(headers, rows, ids=""):
    head = "".join("<th scope=\"col\">"+e(h)+"</th>" for h in headers)
    if not rows:
        body = '<tr><td colspan="'+str(len(headers))+'" class="empty">暂无已识别记录</td></tr>'
    else:
        body = "".join(rows)
    return '<div class="table-wrap"><table><thead><tr>'+head+'</tr></thead><tbody '+ids+'>'+body+'</tbody></table></div>'

def tr(cells, extra=""):
    return "<tr "+extra+">"+"".join("<td>"+c+"</td>" for c in cells)+"</tr>"

def metric(label, value, sub):
    return '<div class="metric"><div class="label">'+e(label)+'</div><div class="num">'+e(value)+'</div><div class="sub">'+e(sub)+'</div></div>'

def panel(id_, heading, body, right="", padded=False):
    return '<section class="panel" id="'+e(id_)+'"><div class="panel-head"><h2>'+e(heading)+'</h2>'+right+'</div>'+('<div class="panel-body">'+body+'</div>' if padded else body)+'</section>'

def render(d, titles):
    issues, tasks, logs = d["issues"], d["tasks"], d["logs"]
    count = d["issue_counts"]
    storage = d["storage"]
    status_options = ["待办","进行中","待验证","已完成","暂停/阻塞","未知"]
    variants = {"已完成":"good","进行中":"info","待验证":"warn","暂停/阻塞":"bad"}
    bars = ""
    total = tasks["recognized"]
    for label in status_options:
        n = tasks["counts"].get(label, 0)
        pct = round(100*n/max(total,1), 1)
        bars += '<div class="bar-row"><span>'+e(label)+'</span><div class="bar-bg" role="img" aria-label="'+e(str(n)+' 条')+'"><div class="bar" style="width:'+str(pct)+'%"></div></div><span class="count">'+str(n)+'</span></div>'
    bars += '<p>仅统计可识别的结构化任务表，不代表完整项目进度。</p>'
    volumes = ""
    for name, item in storage.items():
        limit=item["soft_limit_bytes"]
        percent=round(min(100,100*item["bytes"]/limit),1) if limit else 0
        volumes += '<div class="storage-row"><div class="storage-title"><span>'+e(name)+'</span><span>'+e(size(item["bytes"]))+' / '+e(size(limit))+'</span></div><div class="bar-bg" role="img" aria-label="已统计容量"><div class="bar '+('over' if limit and item["bytes"]>limit else '')+'" style="width:'+str(percent)+'%"></div></div><small>'+e(str(item["files"])+' 个普通文件'+(' · 部分统计' if item["partial"] else '')+(' · 目录缺失' if not item["exists"] else ''))+'</small></div>'
    volumes+='<p>项目磁盘剩余 '+e(size(d["disk_free_bytes"]))+'；软上限不是删除命令。</p>'
    issue_rows=[tr([chip("需处理" if x["severity"]=="error" else "待核对","bad" if x["severity"]=="error" else "warn"),e(x["path"]),e(x["message"])]) for x in issues]
    task_rows=[tr([e(x["id"])]+([e(x.get("title",""))] if titles else [])+[chip(x["status"],variants.get(x["status"],""))], 'data-status="'+e(x["status"])+'"') for x in tasks["rows"]]
    filters='<div class="controls"><small id="task-visible"></small><input id="task-search" aria-label="搜索任务" placeholder="搜索任务 ID'+(' / 标题' if titles else '')+'"><select id="task-status" aria-label="任务状态"><option value="">全部状态</option>'+''.join('<option>'+e(x)+'</option>' for x in status_options)+'</select></div>'
    log_rows=[tr([e(x["time"])]+([e(x.get("title",""))] if titles else [])) for x in logs["recent"]]
    doc_rows=[tr([e(x),chip("已统计" if s["exists"] else "目录缺失","good" if s["exists"] and not s["partial"] else "warn"),e(s["files"]),e(size(s["bytes"])),e("部分统计" if s["partial"] else "已统计普通文件")]) for x,s in ((".ai-memory",d["memory"]),("docs",d["docs"]))]
    tool_rows=[tr([e(x["candidate"]),e(x["path"]),chip("待实测","warn")]) for x in d["tools"]["found"]]
    backup_rows=[tr([e(x["path"]),e(x["category"]),chip("清单一致" if x.get("inventory_matches") else "待核对","good" if x.get("inventory_matches") else "warn"),e(size(x.get("bytes"))),e("有" if x.get("has_recovery_notes") else "未核对/无")]) for x in d["backups"]["sets"]]
    menu=[("overview","总览"),("health","项目检查"),("coordination","记忆与协作"),("tasks","任务状态"),("logs","修改日志"),("docs","正式文档"),("storage","存储与备份"),("tools","工具接入")]
    nav=''.join('<a href="#'+k+'"><span class="dot"></span>'+v+'</a>' for k,v in menu)
    content=''.join([
        '<header id="overview"><div><h1>项目记忆控制台</h1><p>项目本地快照 · AI Project Memory Manager V5.0</p></div><div class="timestamp">生成时间（UTC）<br>'+e(d["generated_at"])+'</div></header>',
        '<div class="banner">离线只读快照；不会自动同步、修复或清理。'+("显示任务与日志标题，可能包含项目机密，请勿外传。" if titles else "元数据模式：不嵌入任务标题、日志摘要或正文。")+' 重新运行 dashboard 命令更新。</div>',
        '<div class="grid4">'+metric("核心文件",str(d["core_present"])+"/"+str(d["core_expected"]),"仅检查存在且非空")+metric("已识别任务",total,"结构化任务表")+metric("待核对 / 错误",count.get("warning",0)+count.get("error",0),str(count.get("error",0))+" 项结构/日志错误")+metric("月度日志 ID",logs["archive_ids"],str(logs["files_checked"])+" 份日志已读取")+'</div>',
        '<div class="columns">'+panel("task-breakdown","任务状态分布",bars,padded=True)+panel("storage-summary","存储空间",volumes,padded=True)+'</div>',
        panel("coordination","长期记忆与多 AI 协作",table(["检查项","当前状态","说明"],[
            tr([e("摘要封签"),e({"matches_sealed_sources":"来源指纹一致","stale":"待复核","unsealed":"未封签","invalid":"无效"}.get(d.get("context",{}).get("digest_status"),"未检查")),e("仅核对列出的来源指纹")]),
            tr([e("活动认领"),e(d.get("coordination",{}).get("active","未知")),e("协作约定，非强制锁")]),
            tr([e("超期认领"),e(d.get("coordination",{}).get("overdue","未知")),e("不会自动释放")])
        ]),'<small>不展示执行者/范围正文</small>'),
        panel("health","项目健康检查",table(["等级","路径","检查结果"],issue_rows),'<small>结构、日志与存储检查</small>'),
        panel("tasks","任务列表",table(["任务 ID"]+(["标题"] if titles else [])+["状态"],task_rows,'id="task-rows"'),filters),
        panel("logs","最近修改日志",table(["日志时间（原记录）"]+(["标题"] if titles else []),log_rows),'<small>主日志 '+str(logs["main_ids"])+' 个 ID · 月度 '+str(logs["archive_ids"])+' 个 ID</small>'),
        panel("docs","项目资料与正式文档",table(["目录","状态","文件数","逻辑大小","范围"],doc_rows)),
        panel("storage","备份单元",table(["相对路径","类别","清单校验","大小","恢复说明"],backup_rows),'<small>只读；不执行恢复'+(' · 列表已截断' if d["backups"]["partial"] else '')+'</small>'),
        panel("tools","AI 工具接入候选",table(["工具 / 入口","项目相对路径","实机状态"],tool_rows),'<small>不安装、不修改配置</small>'),
        '<div class="footer">检查提示不代表业务测试、文档完整性或安全审计。敏感信息模式请使用 doctor --scan-secrets（经授权）。</div>'
    ])
    return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'"><title>项目记忆控制台</title><style>'+CSS+'</style></head><body><div class="layout"><aside class="sidebar"><div class="brand"><div class="logo">M</div><div>项目共享记忆<small>AI Project Memory</small></div></div><nav class="nav" aria-label="页面导航">'+nav+'</nav><div class="bottom">V5.0 · 本地快照<br>不上传项目数据<br>Git 可选</div></aside><main>'+content+'</main></div><script>'+SCRIPT+'</script></body></html>'
