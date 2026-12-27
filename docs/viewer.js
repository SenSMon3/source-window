"use strict";
const $ = id => document.getElementById(id);
function el(tag, text = "", cls = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
const examples = RECORDS.items;
const [v1,v2] = RECORDS.revisions;
$("a").textContent = v1.slice(0,7);
$("b").textContent = v2.slice(0,7);
let current = 0, expanded = false, selected = 0;
const t = locale.text;
let original = false;
const outcomes = {
  changed: ["退款到账时间", "内容已改", "原先的十个工作日已经改为三个工作日。引用位置没变，回答需要更新。"],
  moved: ["重复扣款", "位置变动", "原文没变。文件开头新增一节，引用从第 4 行移到了第 8 行。"],
  renamed: ["传感器指示灯", "文件改名", "旧路径已失效。新版只有一个文件和旧文件的内容完全一致。"],
  ambiguous: ["转移所有权", "多处匹配", "个人账户和团队账户两节都出现了同一句话。需要结合上下文选择。"],
  removed: ["试用时长", "文件已删", "新版里找不到这个文件，也没有内容完全相同的副本。"],
  unchanged: ["重置密码", "引用有效", "新版的路径、行号和引文都与保存时一致。"]
};
// Translations are a reading aid. The revision IDs and ranks always refer to the original files.
const handbook = {
  "# Returns":"# 退货", "## Refunds":"## 退款",
  "Refunds reach the original payment method within ten business days.":"退款会在十个工作日内原路退回。",
  "Refunds reach the original payment method within three business days.":"退款会在三个工作日内原路退回。",
  "A gift card refund goes back to the same gift card.":"礼品卡支付的款项会退回原卡。",
  "## Return label":"## 退货面单",
  "Print the prepaid return label from Order history.":"在订单记录中打印已付邮资的退货面单。",
  "A label expires fourteen days after issue.":"面单自开出之日起十四天内有效。",
  "## Damaged items":"## 商品破损",
  "Photograph the packaging and the damaged item before sending the parcel back.":"寄回前，请拍下外包装和破损的商品。",
  "# Billing":"# 账务", "## Duplicate card charge":"## 银行卡重复扣费",
  "If two payments have settled for one invoice, send both transaction IDs to billing.":"同一张账单若有两笔扣款都已入账，请将两笔交易的编号发给账务组。",
  "Never include a full card number in a ticket.":"请勿在工单中填写完整卡号。",
  "## Pending card payment":"## 待处理的银行卡付款",
  "A pending authorization drops off after seven business days.":"待处理的预授权会在七个工作日后解除。",
  "A pending authorization drops off after five business days.":"待处理的预授权会在五个工作日后解除。",
  "Only settled entries appear on a monthly statement.":"月结单只列出已入账的交易。",
  "## Correcting an invoice":"## 更正发票",
  "Update the billing address before exporting the invoice as a PDF.":"导出 PDF 发票前，请先更新账单地址。",
  "Tax identification changes apply to the next invoice.":"税号变更从下一张发票起生效。",
  "## Before you write in":"## 联系我们前",
  "A receipt and an invoice have different reference numbers.":"收据和发票的编号不同。",
  "# Devices":"# 设备", "## Status lights":"## 状态灯",
  "Three amber flashes mean the sensor battery is low.":"橙色指示灯连闪三次，表示传感器电量低。",
  "A steady blue light means the sensor has paired.":"蓝灯常亮，表示传感器已配对。",
  "## Pairing":"## 配对",
  "Hold the recessed button for eight seconds to clear the previous pairing.":"按住凹槽内的按键八秒即可清除原配对。",
  "# Ownership":"# 所有权",
  "The recipient must accept the transfer invitation.":"接收方必须接受转移邀请。",
  "Only the current owner can open a transfer.":"只有当前所有者能发起转移。",
  "## Personal accounts":"## 个人账户", "## Team accounts":"## 团队账户",
  "# Free trials":"# 免费试用",
  "A trial lasts twenty-one days.":"试用期为二十一天。",
  "A trial workspace can have four editors.":"试用工作区最多可有四名编辑。",
  "# Account access":"# 账户登录", "## Lost device":"## 设备丢失",
  "Use a recovery code to sign in after losing the authenticator.":"无法使用验证器时，请用恢复码登录。",
  "Each code works once.":"每个恢复码只能使用一次。",
  "## Password reset":"## 重置密码",
  "A password reset link expires in fifteen minutes.":"密码重置链接十五分钟后失效。",
  "Requesting another link invalidates the previous one.":"再次申请链接后，旧链接立即失效。",
  "## Single sign-on":"## 单点登录",
  "Workspace owners can enforce SSO after verifying the company domain.":"验证企业域名后，工作区所有者可以强制使用单点登录。",
  "The archive omits deleted conversations.":"导出文件不包含已删除的对话。",
  "A parcel scan can take up to 48 hours to appear in the tracking history.":"包裹扫描后，物流记录最长可能要等 48 小时才更新。",
  "Seat reductions take effect on the next renewal date.":"席位数减少将在下次续费时生效。",
  "You can edit the delivery address until the warehouse prints a shipping label.":"仓库打印发货面单前可以修改收货地址。",
  "An owner can download a ZIP archive under Settings > Export.":"所有者可以在“设置 > 导出”中下载 ZIP 压缩包。",
  "If tracking says delivered, check the mailroom before opening a carrier claim.":"物流显示已送达时，请先向收发室核实，再向承运商申诉。",
  "Deleted workspaces remain recoverable for thirty days.":"工作区删除后三十天内可以恢复。",
  "Cancelling a subscription keeps the workspace available until the end of the paid term.":"取消订阅后，工作区仍可用到本次付费周期结束。"
};
function translated(line) {
  return locale.zh && !original ? handbook[line] ?? line : line;
}
function lineNo(n) { return t("Line " + n, "第 " + n + " 行"); }
// Only the draft is editable. The saved quotation and both source files stay
// intact so the reader can check any proposed edit against the recorded lines.
let previewing = false;
let lensEdition = 1;
const lineRef = (file, n) => file + " · L" + n;

function changedWords(saved, replacement) {
  // Keep English words intact. In the handbook translation, the edit can be
  // just a single character. Compare text in the language currently on screen.
  const tokens = value => value.match(/[a-z]+|\d+|[\s\S]/giu) || [];
  const old = tokens(saved), next = tokens(replacement);
  let i = 0, j = 0;
  while (i < old.length && old[i] === next[i]) i++;
  while (i+j < Math.min(old.length,next.length) && old[old.length-1-j] === next[next.length-1-j]) j++;
  return [
    old.slice(0,i).join(""), old.slice(i,old.length-j).join(""),
    next.slice(i,next.length-j).join(""), old.slice(old.length-j).join("")
  ];
}

function proof() {
  const item = examples[current];
  const {status, matches, path, line, target, after} = item;
  const latest = lensEdition === 2;
  const old = translated(item.quote);
  const n = matches[selected] ?? line;
  const lines = after?.split("\n");
  const from = lineRef(path,line), to = lines && lineRef(target,n);
  const draft = $("draft"), where = $("location");
  const v2 = latest || previewing;
  const moved = status === "moved" || status === "renamed";
  $("proof").dataset.state = previewing ? "edited" : latest ? status : "saved";
  $("inspect-v1").setAttribute("aria-pressed",!v2);
  $("inspect-v2").setAttribute("aria-pressed",v2);
  $("proof-label").textContent = previewing ? t("Local preview","修改预览")
    : latest ? t("Quote check","引文核对") : t("Saved quote","原引文");
  draft.replaceChildren();
  where.replaceChildren();
  if (status === "changed") {
    const [prefix, was, now, suffix] = changedWords(old,translated(lines[n-1]));
    draft.append(prefix);
    if (!v2) draft.append(el("mark",was));
    else {
      if (previewing) draft.append(el("ins",now));
      else {
        const pair = el("span","","correction");
        pair.append(el("del",was)," → ",el("ins",now));
        draft.append(pair);
      }
    }
    draft.append(suffix);
  } else if (status === "removed" && v2) {
    draft.append(previewing ? t("No quote. The trial length needs a new source.","这条引文已移除。试用时长还需要新出处。") : el("del",old));
  } else draft.textContent = old;

  if (!v2) where.textContent = from;
  else if (status === "removed") where.textContent = t("Missing in v2","新版已删除") + " · " + path;
  else if (status === "ambiguous") {
    const section = lines.slice(0,n-1).findLast(value => value.startsWith("## "));
    where.textContent = to + " · " + translated(section).replace(/^## /,"");
  } else if (moved && !previewing) where.append(el("del",from)," → ",el("ins",to));
  else where.textContent = to;

  const actions = {
    changed: t("Use the new wording","换成新原文"),
    moved: t("Use line " + n,"改引第 " + n + " 行"),
    renamed: t("Use " + target,"改引 " + target),
    ambiguous: t("Try line " + n,"试用第 " + n + " 行"),
    removed: t("Remove quote","移除引文"),
    unchanged: t("Keep the quote","保留引文")
  };
  $("apply-fix").textContent = previewing ? t("Undo preview","撤销预览") : actions[status];
  if (previewing && status === "unchanged") where.append(t(" · Verified"," · 核对通过"));
}

function scan(p) {
  const item = examples[current];
  const target = item.matches[selected] ?? item.line;
  const originalLine = "L" + item.line, newLine = "L" + target;
  const symbols = {
    changed: [t("10 days","10 天"),t("3 days","3 天"),t("10 → 3 business days","10 个工作日 → 3 个工作日")],
    moved: [originalLine, newLine, t("Same text, new line","原句移到了第 " + target + " 行")],
    renamed: [item.path.replace(".md",""),item.target.replace(".md",""),t("Same file, new name","文件改了名，内容没变")],
    ambiguous: [originalLine,newLine,t("Two matches. Check " + newLine,"两处匹配，当前看第 " + target + " 行")],
    removed: [item.path,t("Gone","已删除"),t("The file is missing","原文件已删除")],
    unchanged: [originalLine,newLine,t("Exact match","原文和位置一致")]
  };
  const [a,b,result] = symbols[item.status];
  function text(id,str) { if ($(id).textContent !== str) $(id).textContent = str; }
  text("vOld",a);text("vNew",b);
  const stale = ["changed","removed"].includes(item.status);
  const uncertain = item.status === "ambiguous";
  const shift = item.status === "moved" || uncertain ? (target > 4 ? 14 : -12) : 0;
  const u = Math.min(1, Math.max(0, (p-.18)/.42)), x = u*u*(3-2*u);
  const ended = p >= .68;
  const edition = x < .5 ? 1 : 2;
  if (edition !== lensEdition) {
    lensEdition = edition;
    proof();
  }
  $("seek").value = Math.round(p*100);
  $("seek").setAttribute("aria-valuetext", (edition === 1 ? "v1 · " + a : "v2 · " + b));
  $("beam").setAttribute("transform","translate(0 "+(15*Math.sin(p*8*Math.PI))+")");
  $("beam").style.opacity = u>0 && u<1 || ended ? 0 : .7;
  $("trail").setAttribute("stroke-dashoffset",-x*54);
  $("hints").style.opacity = .44+.56*Math.sin(Math.PI*x);
  $("crossOut").setAttribute("stroke-dasharray","78");
  $("crossOut").setAttribute("stroke-dashoffset",78*(1-Math.min(1,Math.max(0,(p-.68)/.1))));
  $("disc").setAttribute("r",16*Math.min(1,Math.max(0,(p-.68)/.065)));
  const ink = stale ? "#c34b3d" : uncertain ? "#a86a0d" : "#168169";
  const long = item.status === "renamed" || item.status === "removed";
  const size = long ? 1.38 : item.status==="changed" ? 1.24 : 1;
  $("vOld").style.fontSize = $("vNew").style.fontSize = long ? "15px" : "";
  $("search").setAttribute("transform","translate("+(99+x*239)+" "+(73+shift*x-Math.sin(u*Math.PI)*25)+") scale("+size+")");
  $("paperV2").style.opacity = item.status === "removed" && ended ? .35 : 1;
  $("focusLine").setAttribute("transform","translate(0 "+shift+")");
  $("highlighter").setAttribute("fill",!ended?"#e9effa":item.status==="removed"?"#ffdad4":uncertain?"#ffecb3":"#c2efdd");
  $("verdict").setAttribute("transform",item.status === "changed"?"translate(-239 0)":"translate(0 0)");
  $("verdict").style.opacity = ended?1:0;
  $("crossOut").style.opacity = ended && stale?1:0;
  $("disc").setAttribute("fill",ink);
  $("mark").setAttribute("d",stale?"M386 29l12 12m0-12-12 12":uncertain?"M392 27v9m0 6v1":"M385 35l5 5 9-11");
  text("scanText",ended?result:p<.24?t("Read the saved quote","读取旧引文"):t("Look for it in v2","在新版中查找"));
}
const once = new URLSearchParams(location.search).get("play") === "1";
const lens = illustration($("motion"),scan,once ? 4100 : 5700,once);
function compareAt(p) {
  const wasEdited = previewing;
  previewing = false;
  lens.seek(p);
  if (wasEdited) proof();
}
$("seek").oninput = () => compareAt(Number($("seek").value)/100);
$("inspect-v1").onclick = () => compareAt(0);
$("inspect-v2").onclick = () => compareAt(1);
$("apply-fix").onclick = () => {
  previewing = !previewing;
  lens.seek(previewing ? 1 : 0);
  proof();
  $("edit-result").textContent = [$("proof-label"), $("draft"), $("location")].map(d=>d.textContent).join(" · ");
};
$("motion").addEventListener("click",()=>{
  previewing = false;
  proof();
});
$("open-source").onclick = () => {
  const evidence = document.querySelector(".originals");
  evidence.open = true;
  const line = document.querySelector("#after .selected, #after .found, #after .none")
    || evidence.querySelector("summary");
  line.tabIndex = -1;
  line.focus({preventScroll:true});
  (matchMedia("(max-width:650px)").matches ? line : evidence)
    .scrollIntoView({block: line === evidence || innerWidth > 650 ? "start" : "center"});
};

// Dragging either sheet puts the magnifier under the pointer. A keyboard range
// offers the same interaction without requiring precise pointing.
const atlas = $("atlas");
function inspect(event) {
  const matrix = atlas.getScreenCTM();
  if (!matrix) return;
  const local = new DOMPoint(event.clientX,event.clientY).matrixTransform(matrix.inverse());
  const x = Math.max(0,Math.min(1,(local.x-99)/239));
  // Inverse of the smoothstep used for the lens path.
  const u = .5 - Math.sin(Math.asin(1-2*x)/3);
  compareAt(x>.965?1:x<.035?0:.18+.42*u);
}
atlas.addEventListener("pointerdown",event=>{
  if (!event.isPrimary || event.button!==0) return;
  atlas.setPointerCapture(event.pointerId);
  inspect(event);
});
atlas.addEventListener("pointermove",event=>{
  if(atlas.hasPointerCapture(event.pointerId)) inspect(event);
});

function paint(id, text, positions, color, center) {
  const box = $(id);
  box.replaceChildren();
  if (text === null) {
    box.append(el("p",t("File absent from this revision.","这个版本中没有该文件。"),"none"));
    return;
  }
  const rows = text.trimEnd().split("\n");
  const start = expanded ? 0 : Math.max(0, Math.min(center - 3, rows.length - 5));
  rows.forEach((line,i) => {
    if (!expanded && (i < start || i >= start + 5)) return;
    const row = el("div","","row");
    if (positions.includes(i+1)) row.classList.add(color);
    if (positions.length > 1 && i+1 === center) row.classList.add("selected");
    row.append(el("span",String(i+1),"n"),el("span",translated(line)));
    box.append(row);
  });
}
function render() {
  const x = examples[current];
  const target = x.matches[selected] || x.line;
  $("index").textContent = t("Saved quote / 0","已存引文 / 0") + (current+1);
  $("quote").textContent = "“" + translated(x.quote) + "”";
  $("state").className = "status " + x.status;
  $("state").textContent = t(x.status,outcomes[x.status][1]);
  $("reference").textContent = x.path + " · " + lineNo(x.line) + " · v1";
  $("reason").textContent = t(x.reason,outcomes[x.status][2]);
  $("theSource").textContent = original ? "显示检索时保存的原文。" : "当前为译文，匹配结果以英文原文为准。";
  $("raw").textContent = original ? "看译文" : "看原文";
  $("file-a").textContent = x.path;
  $("file-b").textContent = x.target;
  paint("before",x.before,[x.line],x.matches.length ? "ref" : "deleted",x.line);
  paint("after",x.after,x.matches.length ? x.matches : [x.line],x.matches.length > 1 ? "unsure" : "found",target);
  $("mobile").value = String(current);
  [...$("list").children].forEach((b,i)=>b.setAttribute("aria-pressed",String(i===current)));
  $("expand").textContent = expanded ? t("Show excerpt","只看节选") : t("Show full files","展开全文");
  $("expand").setAttribute("aria-expanded",String(expanded));
  $("matches").replaceChildren();
  if (x.matches.length>1) {
    $("matches").append(el("span",t("Matches","匹配位置")));
    x.matches.forEach((line,i) => {
      const b=el("button",lineNo(line));
      b.setAttribute("aria-pressed",String(i===selected));
      b.onclick=()=>{
        selected=i;
        compareAt(1);
        render();
        $("matches").querySelectorAll("button")[i].focus({preventScroll:true});
      };
      $("matches").append(b);
    });
  }
  proof();
}
function select(i) {
  previewing = false;
  current = (i+examples.length)%examples.length;
  expanded = false;
  selected = 0;
  render();
  lens.start();
  history.replaceState(null,"","#"+examples[current].status);
}
examples.forEach((sample,i)=>{
  const b = el("button");
  b.innerHTML='<svg width="16" height="18" viewBox="0 0 16 18" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><path d="M3 1.5H9.5L14 6V16.5H2V1.5Z M9 1.5V6.5H14M5 10H11M5 13H9"/></svg>';
  b.append(el("span",sample.title),el("small",sample.path+" · "+sample.line));
  b.onclick = () => select(i);
  $("list").append(b);
  $("mobile").add(new Option("0"+(i+1)+"   "+sample.title,String(i)));
});
$("mobile").onchange = e=>select(Number(e.target.value));
$("expand").onclick = ()=>{expanded=!expanded;render();};
$("prev").onclick = ()=>select(current-1);
$("next").onclick = ()=>select(current+1);
document.addEventListener("keydown",e=>{
  if ($("review").hidden || ["SELECT","INPUT"].includes(e.target.tagName) || e.altKey || e.metaKey || e.ctrlKey) return;
  if (e.key==="ArrowLeft" || e.key==="ArrowRight"){
    e.preventDefault();
    select(current+(e.key==="ArrowRight"?1:-1));
    if ($("list").contains(e.target)) $("list").children[current].focus();
  }
});
function onHash(){
  const i=examples.findIndex(x=>location.hash==="#"+x.status);
  if (i>=0) {
    current=i;
    previewing=false;
    expanded=false;
    selected=0;
    render();
  }
  lens.start();
  toggle(location.hash==="#results");
}
window.addEventListener("hashchange",onHash);
$("raw").onclick=()=>{original=!original;render();};
function translate() {
  examples.forEach((e,i) => {
    const title=t(e.title,outcomes[e.status][0]);
    $("list").children[i].querySelector("span").textContent=title;
    $("list").children[i].querySelector("small").textContent=t(e.status,outcomes[e.status][1]);
    $("mobile").options[i].textContent="0"+(i+1)+"   "+title;
  });
  render();
  if (!$("evaluation").hidden) {
    const open = [...$("scores").querySelectorAll("details")].map(el=>el.open);
    scores();
    $("scores").querySelectorAll("details").forEach((el,i)=>el.open=!!open[i]);
  }
}
document.addEventListener("languagechange",translate);
onHash();
translate();
function toggle(ranking) {
  $("review").hidden=ranking;
  $("evaluation").hidden=!ranking;
  $("show-review").setAttribute("aria-pressed",String(!ranking));
  $("show-eval").setAttribute("aria-pressed",String(ranking));
  if (ranking) scores();
}
$("show-eval").onclick=()=>{history.replaceState(null,"","#results");toggle(true);};
$("show-review").onclick=()=>{history.replaceState(null,"","#"+examples[current].status);toggle(false);};
$("set").onchange=scores;
$("filter").onchange=scores;
function scores(){
  const data=RECORDS[$("set").value];
  const filter=$("filter").value;
  const rows=data.filter(x=>filter==="all" || x.bucket===filter || (filter==="miss" && x.rank.hybrid!==1));
  const methods=[["lexical","FTS5"],["dense",t("Dense","向量")],["hybrid",t("Hybrid","混合")]];
  $("metrics").replaceChildren();
  const columns=el("div","","cols");
  columns.append(el("span",t("Question","问题原文")));
  for (const [key,name] of methods) {
    columns.append(el("span",name));
    const count=rows.filter(x=>x.rank[key]===1).length;
    const m=el("div",name,"metric");
    const b=el("b",count+" / "+rows.length);
    b.append(el("small",t("  at rank 1","  排名第一")));
    const rail=el("span","","track"),fill=el("span","","fill");
    fill.style.width=100*count/Math.max(1,rows.length)+"%";
    rail.append(fill);
    m.append(b,rail);
    $("metrics").append(m);
  }
  $("scores").replaceChildren(columns);
  rows.forEach(q=>{
    const detail=el("details"), summary=el("summary","","cols"), text=el("div","","detail");
    summary.append(el("span",q.query));
    for (const [key] of methods) summary.append(el("span",q.rank[key] || "—",q.rank[key]===1?"best":""));
    text.append(el("code",q.path+" · "+lineNo(q.line)),el("p",q.excerpt));
    if (locale.zh && handbook[q.excerpt]) text.append(el("p",handbook[q.excerpt]));
    detail.append(summary,text);
    $("scores").append(detail);
  });
  if (!rows.length) $("scores").append(el("p",t("No matching questions.","没有符合筛选条件的问题。"),"none"));
}
