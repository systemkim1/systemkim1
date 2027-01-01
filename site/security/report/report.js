"use strict";
const $ = selector => document.querySelector(selector);
const names = new Map([["review","추가 검토"],["source-fixed","소스 수정 확인"],["backport","기존 백포트"],["outside-range","영향 버전 제외"],["outside-scope","환경 범위 제외"]]);
const el = (tag, text, parent, cls="") => {
  const n = document.createElement(tag);
  n.textContent = text;
  n.className = cls;
  parent.append(n);
  return n;
};
function historyBars(series) {
  const top = Math.max(1,...series.map(r=>r.total));
  for (const r of series) {
    const box = el("div", "", $("#history"), "bar");
    el("b", r.total, box);
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns,"svg");
    svg.setAttribute("viewBox","0 0 30 100");
    svg.setAttribute("aria-hidden","true");
    const rect = document.createElementNS(ns,"rect");
    const height = r.total / top * 100;
    for (const [key,value] of Object.entries({x:3,y:100-height,width:24,height,rx:3})) rect.setAttribute(key,String(value));
    svg.append(rect);
    box.append(svg);
    el("div",r.time.slice(5,10).replace("-","/")+"\n"+r.time.slice(11,16),box);
  }
}
function display(data) {
  if (!/^\d+$/.test(data.run) || data.rows.length !== data.total) throw Error("Invalid report");
  $("#run").href = "https://github.com/systemkim1/systemkim1/actions/runs/" + data.run;
  const age = Date.now() - Date.parse(data.time);
  $("#status").textContent = "게시된 검사 기준  " + data.time.slice(0,16).replace("T"," ") + " KST" +
    (age>36*3600000 ? " · 36시간 이상 경과, 실행 기록을 확인하세요." : "");
  for (const [label,n,alert] of [["원시 경고",data.total],["신규",data.delta?.added,true],["재검사 미탐지",data.delta?.absent],["KEV 일치 CVE",data.kev_count,true]]) {
    const card=el("div",label,$("#stats"),alert && n>0?"stat alert":"stat");
    el("b",n==null?"비교 불가":n+"건",card);
  }
  $("#explain").textContent = "고유 CVE "+data.unique+"건을 검사 당시의 KEV "+data.catalog.toLocaleString("ko-KR")+"건과 대조했습니다. 일치 여부만으로 침해나 안전을 판단할 수 없습니다.";
  historyBars(data.history);
  for (const [state,name] of names) {
    const item=el("div",name,$("#states"),"item");
    el("b",data.rows.filter(r=>r.state===state).length+"건",item);
    $("#state").add(new Option(name,state));
  }
  for(const level of new Set(data.rows.map(r=>r.severity))) $("#severity").add(new Option(level,level));
  function refresh(){
    const term=$("#query").value.trim().toLowerCase();
    const rows=data.rows.filter(r=>(!$("#kev").checked || r.kev) &&
      (!$("#severity").value || r.severity===$("#severity").value) &&
      (!$("#state").value || r.state===$("#state").value) &&
      [r.cve,r.package].some(v=>(v||"").toLowerCase().includes(term)));
    const tbody=$("tbody");
    tbody.replaceChildren();
    for(const r of rows){
      const tr=el("tr","",tbody);
      const id=el("td","",tr);
      if(/^CVE-[0-9]{4}-[0-9]{4,19}$/.test(r.cve)) el("a",r.cve,id).href="https://nvd.nist.gov/vuln/detail/"+r.cve;
      else id.textContent="CVE 미지정";
      el("td",r.package||"—",tr);
      el("td",r.severity,tr,["HIGH","CRITICAL"].includes(r.severity)?"high":"");
      el("td",names.get(r.state)||"추가 검토",tr);
      el("td",r.kev?"일치":r.cve?"미일치":"대조 불가",tr,r.kev?"high":"");
    }
    $("#count").textContent = "전체 "+data.total+"건 중 "+rows.length+"건 표시"+(rows.length?"":" · 조건에 맞는 경고가 없습니다.");
  }
  $(".filters").addEventListener("input",refresh);
  $("#clear").onclick=()=>{for(const id of ["#query","#state","#severity"]) $(id).value=""; $("#kev").checked=false;refresh();};
  $("#print").onclick=()=>window.print();
  refresh();
  $("#report").hidden=false;
}
fetch("./summary.json",{cache:"no-store"}).then(r=>{
  if(!r.ok) throw Error("No report");
  return r.json();
}).then(display).catch(()=>{$("#status").textContent="검사 자료를 확인할 수 없습니다. 잠시 후 다시 시도하세요.";});
