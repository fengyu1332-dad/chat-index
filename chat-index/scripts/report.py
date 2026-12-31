import json, os, sys, tempfile, re
from pathlib import Path
from html import escape as e
from datetime import datetime

def check(ok, msg="Invalid data"):
    if not ok:
        raise ValueError(msg)

def require(x, keys):
    for k in keys.split():
        check(isinstance(x.get(k), str) and x[k].strip(), k)

def plan(d):
    if "tasks" not in d:
        return ""
    active, pending, closed = [], [], []
    for k,t in sorted(d["tasks"].items(),key=lambda item:item[1]["order"]):
        group = closed if t["status"] in ("已完成","已取消") else pending if t["status"]=="待确认" else active
        meta = " · ".join(label+t[f] for f,label in (("owner","负责人 "),("due","期限 "),("needs","前置条件 "),("output","交付 ")) if t.get(f))
        topic=t["topic"]
        group.append(f'<li id="{k}"><strong>{k} · {e(t["status"])}</strong><p>{e(t["action"])}</p><small>{e(meta)}</small><small><a href="#{topic}">{topic} · {e(d["topics"][topic]["title"])}</a>　{e(t["source"])}</small></li>')
    def rows(items):
        return "<ol>"+"".join(items)+"</ol>"
    out='<article id="plan"><h2>下一阶段工作清单</h2>'
    out+=rows(active) if active else '<p>当前没有已确定且未完成的工作。</p>'
    if pending:
        out+='<h3>待确认的建议</h3>'+rows(pending)
    if closed:
        out+=f'<details><summary>已完成及已取消（{len(closed)}）</summary>'+rows(closed)+'</details>'
    return out+'</article>'

def prompt_box(d,k,t):
    topic=d["topics"][t["topic"]]
    lines=[f'请继续《{d["title"]}》中的任务 {k}（{t["status"]}）——{t["action"]}',
           f'相关讨论（{t["topic"]} · {topic["title"]}）记录如下。{topic["current"]}']
    for field,label in (("context","上次进度与约束"),("needs","前置条件"),("due","期限"),("output","预期交付")):
        if t.get(field):
            lines.append("【"+label+"】"+t[field])
    lines.append("请先用两三句话回顾目标、已确认事项和剩余工作，区分已知事实和待核实信息。")
    if t["status"]=="受阻":
        lines.append("先核对阻碍是否已解除。若仍受阻，请说明需要补充什么，并先做不依赖该条件的部分。")
    lines.append("下一步请"+(t.get("next_step") or {"待开始":"从第一个可执行步骤开始，给出初稿或初步结果。","进行中":"接着上次停下的地方完成剩余部分，保留已确认的决定。","受阻":"给出解除阻碍的具体方案和条件满足后的第一步。"}[t["status"]]))
    lines.append("请直接给出本次能完成的成果，标明仍待核实的内容。若缺少关键文件或信息，只询问必要的部分。")
    text=e(chr(10).join(lines))
    return f"""<details class="resume"><summary>查看续做提示词</summary><p id="prompt-{k}">{text}</p><button hidden type="button" data-copy="prompt-{k}">复制提示词</button><small role="status"></small></details>"""

COPY="""<script>
document.querySelectorAll('button[data-copy]').forEach(b=>{
 b.hidden=false;
 b.onclick=async()=>{
 const p=document.getElementById(b.dataset.copy),msg=b.nextElementSibling;
 try{await navigator.clipboard.writeText(p.textContent);msg.textContent='已复制，可粘贴到聊天中。'}
 catch(err){const r=document.createRange();r.selectNodeContents(p);const s=getSelection();s.removeAllRanges();s.addRange(r);msg.textContent='已选中，请按 Ctrl+C 或使用系统复制。'}
 };
});
</script>"""
STYLE=""".resume{margin:10px 0 22px;padding:12px 16px;border-radius:10px;background:#eff7f5}.resume summary,button{cursor:pointer;color:#05685b;font-weight:600}.resume p{margin:12px 0;user-select:all}button{color:white;background:#086658;border:0;padding:8px 16px;border-radius:6px;font-size:15px}"""

def unfinished(d):
    items=[]
    counts=dict.fromkeys(["待开始","进行中","受阻"],0)
    for k,t in sorted(d["tasks"].items(),key=lambda pair:pair[1]["order"]):
        status=t["status"]
        if status not in counts:
            continue
        counts[status]+=1
        topic=t["topic"]
        due=" · 期限 "+e(t["due"]) if t.get("due") else ""
        box=prompt_box(d,k,t) if d.get("layout")==22 else ""
        items.append(f'<li><a href="#{k}">{k}</a>　<strong>{status}</strong>{due}<p>{e(t["action"])}</p><small><a href="#{topic}">{topic} · {e(d["topics"][topic]["title"])}</a></small>{box}</li>')
    summary="　·　".join(f"{label} {n}" for label,n in counts.items())
    content=f'<small>{summary}</small><ol>{"".join(items)}</ol>' if items else "<p>目前没有未完成的已确定工作。</p>"
    return f'<article id="unfinished"><h2>未完成工作汇总（{len(items)}）</h2>{content}<a href="#top">↑ 返回索引</a></article>'

def render(d):
    modern=d.get("layout") in (21,22)
    css,js=(STYLE,COPY) if d.get("layout")==22 else ("","")
    jump='<a href="#unfinished">↓ 未完成工作汇总</a>' if modern else ""
    footer=unfinished(d) if modern else ""
    nav, body = [], []
    for k,t in d["topics"].items():
        title=e(k+" · "+t["title"])
        nav.append(f'<a href="#{k}">{title}<small>{e(t["status"])}</small></a>')
        rows=[]
        for event in d["events"]:
            for c in event["changes"]:
                if c["id"]==k:
                    rows.append(f'<li><small>{e(event["date"])} · {e(c["source"])} · {e(c["status"])}</small><p>{e(c["detail"])}</p></li>')
        body.append(f'<article id="{k}"><h2>{title}</h2><strong>{e(t["status"])}</strong><p>{e(t["current"])}</p><h3>讨论与变更</h3><ol>{"".join(rows)}</ol><a href="#top">↑ 返回索引</a></article>')
    state=json.dumps(d,ensure_ascii=False).replace("<",r"\u003c")
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(d['title'])} · 聊天概述</title><style>
body{{background:#f2f5f4;color:#183637;font:16px/1.75 system-ui;margin:auto;max-width:900px;padding:5vw}}
header,article,nav{{background:white;border-radius:18px;padding:clamp(18px,4vw,40px);margin-bottom:24px;overflow-wrap:anywhere}}
header{{background:#103f42;color:white}}h1,h2,h3{{line-height:1.35;margin:10px 0}}h3{{font-size:1em}}
small{{display:block;opacity:.82}}a,strong{{color:#05685b}}nav a{{display:block;padding:10px;text-decoration:none;border-bottom:1px solid #dae6e5}}
nav a:hover,:target{{background:#e4f7ee}}p{{white-space:pre-wrap}}li{{margin-top:16px}}li p{{margin:0}}
{css}</style><body id="top"><header><small>聊天概述　/　第 {d['revision']} 次整理　·　{d['events'][-1]['date']}</small>
<h1>{e(d['title'])}</h1><p>{e(d['overview'])}</p><small>覆盖范围　{e(d['coverage'])}</small></header>
{plan(d)}<nav><h2>主题索引</h2>{''.join(nav)}{jump}</nav>{''.join(body)}{footer}<script type="application/json" id="record">{state}</script>{js}</body></html>"""

def read(path):
    if not path.exists():
        return dict(thread=thread,revision=0,cursor="",topics={},events=[])
    raw=path.read_text(encoding="utf-8-sig")
    d=json.loads(raw.split('<script type="application/json" id="record">',1)[1].split('</script>',1)[0])
    check(d["thread"]==thread,"Wrong conversation")
    check(render(d)==raw,"External edits detected")
    return d

def merge(p):
    d=read(path)
    if p=="refresh":
        check("tasks" in d,"Backfill tasks first")
        if d.get("layout")==22:
            return "Already current"
        return save(d)
    require(p,"thread title overview coverage cursor")
    check(p["thread"]==thread,"Wrong conversation")
    backfill = "tasks" not in d and d["revision"]>0 and p["cursor"]==d["cursor"] and not p["changes"]
    if not backfill and any(x["cursor"]==p["cursor"] for x in d["events"]):
        return "Already indexed"
    check(d["revision"]==p["base"],"Stale revision")
    check(isinstance(p["changes"],list) and (p["changes"] or backfill or p.get("tasks")))
    seen=set()
    for c in p["changes"]:
        require(c,"id title status current source detail")
        k=c["id"]
        check(re.fullmatch("T[0-9]{3,}",k) and k not in seen)
        seen.add(k)
        d["topics"][k]={a:c[a] for a in ("title","current","status")}
    tasks=d.setdefault("tasks",{})
    check(isinstance(p["tasks"],list),"Provide task changes or []")
    seen=set()
    for t in p["tasks"]:
        require(t,"id topic action status source")
        k=t["id"]
        check(re.fullmatch("A[0-9]{3,}",k) and k not in seen)
        seen.add(k)
        check(t["topic"] in d["topics"],"Unknown topic")
        check(t["status"] in ("待确认","待开始","进行中","受阻","已完成","已取消"))
        check(type(t.get("order")) is int and t["order"]>0)
        check(all(isinstance(t.get(f,""),str) for f in ("owner","due","needs","output","context","next_step")))
        tasks[k]={**tasks.get(k,{}),"context":"","next_step":"",**t}
    d["events"].append(dict(tasks=p["tasks"],cursor=p["cursor"],changes=p["changes"],date=datetime.now().astimezone().isoformat(timespec="minutes")))
    d.update({k:p[k] for k in ("cursor","title","overview","coverage")})
    d["revision"]+=1
    return save(d)

def save(d):
    d["layout"]=22
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
    try:
        tmp.write_text(render(d),encoding="utf-8")
        check(read(tmp)==d)
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)
    return str(path)

if __name__=="__main__":
    thread=os.getenv("CODEX_THREAD_ID") or os.getenv("CHAT_INDEX_ID")
    check(thread and re.fullmatch("[a-zA-Z0-9_-]{1,120}",thread),"Need verified conversation ID")
    path=Path(sys.argv[1]).resolve()/("chat-index-"+thread+".html")
    if len(sys.argv)==2:
        print(json.dumps({k:v for k,v in read(path).items() if k!="events"},ensure_ascii=False))
    else:
        lock=path.with_suffix(".lock")
        handle=lock.open("x")
        try:
            with handle:
                print(merge("refresh" if sys.argv[2]=="--refresh" else json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig"))))
        finally:
            lock.unlink()
