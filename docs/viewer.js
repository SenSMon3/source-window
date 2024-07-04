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
function paint(id, text, positions, color, center) {
  const box = $(id);
  box.replaceChildren();
  if (text === null) {
    box.append(el("p","File absent from this revision.","none"));
    return;
  }
  const rows = text.trimEnd().split("\n");
  const start = expanded ? 0 : Math.max(0, Math.min(center - 3, rows.length - 5));
  rows.forEach((line,i) => {
    if (!expanded && (i < start || i >= start + 5)) return;
    const row = el("div","","row");
    if (positions.includes(i+1)) row.classList.add(color);
    if (positions.length > 1 && i+1 === center) row.classList.add("selected");
    row.append(el("span",String(i+1),"n"),el("span",line));
    box.append(row);
  });
}
function render() {
  const x = examples[current];
  const target = x.matches[selected] || x.line;
  $("index").textContent = "Saved quote / 0" + (current+1);
  $("quote").textContent = "“" + x.quote + "”";
  $("state").className = "status " + x.status;
  $("state").textContent = x.status;
  $("reference").textContent = x.path + " · line " + x.line + " · v1";
  $("reason").textContent = x.reason;
  $("file-a").textContent = x.path;
  $("file-b").textContent = x.target;
  paint("before",x.before,[x.line],x.matches.length ? "ref" : "deleted",x.line);
  paint("after",x.after,x.matches.length ? x.matches : [x.line],x.matches.length > 1 ? "unsure" : "found",target);
  $("mobile").value = String(current);
  [...$("list").children].forEach((b,i)=>b.setAttribute("aria-pressed",String(i===current)));
  $("expand").textContent = expanded ? "Show excerpt" : "Show full files";
  $("expand").setAttribute("aria-expanded",String(expanded));
  $("matches").replaceChildren();
  if (x.matches.length>1) {
    $("matches").append(el("span","Matches"));
    x.matches.forEach((line,i) => {
      const b=el("button","Line "+line);
      b.setAttribute("aria-pressed",String(i===selected));
      b.onclick=()=>{selected=i;render();$("matches").querySelectorAll("button")[i].focus();};
      $("matches").append(b);
    });
  }
}
function select(i) {
  current = (i+examples.length)%examples.length;
  expanded = false;
  selected = 0;
  render();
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
  if ($("review").hidden || e.target.tagName==="SELECT" || e.altKey || e.metaKey || e.ctrlKey) return;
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
    expanded=false;
    selected=0;
    render();
  }
}
window.addEventListener("hashchange",onHash);
onHash();
render();
