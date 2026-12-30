"use strict";
function compare(product, value) {
  const v = value.trim();
  if (product === "mail") {
    if (/^2026-12[b-z]$/.test(v)) return "met";
    if (/^2026-12a?$/.test(v)) return "update";
  }
  if (product === "webmin" && /^2\.\d{3}$/.test(v)) {
    if (Number(v) <= 2.680) return "update";
    if (Number(v) >= 2.690) return "met";
  }
  if (/^[1-9]\d?\.(0|[1-9]\d?)\.(0|[1-9]\d{0,3})$/.test(v)) {
    const [major, minor, patch] = v.split(".").map(Number);
    if (product === "paper" && major <= 24) return "upgrade";
    const targets = {paper: {25: 15, 26: 8}, mongo: {8: 29, 9: 3}};
    const floor = targets[product]?.[major];
    if (minor === 0 && typeof floor === "number") return patch >= floor ? "met" : "update";
  }
  return "unknown";
}
if (typeof document !== "undefined") {
  const select = document.querySelector("select");
  const input = document.querySelector("#version");
  const result = document.querySelector("output");
  const articles = [...document.querySelectorAll("main article")];
  const fetched = document.querySelector("#feed-fetched");
  const freshness = document.querySelector("#feed-freshness");
  if (fetched && freshness) {
    const age = Date.now() - Date.parse(fetched.dateTime);
    freshness.textContent = Number.isFinite(age) && age >= 0 && age < 12 * 3600 * 1000
      ? "최근 12시간 이내 성공 수집 · 원본 공지의 날짜는 별도 표시"
      : "갱신 지연 또는 시각 확인 필요 · 공식 출처를 직접 확인하세요.";
  }
  for (const a of articles) select.add(new Option(a.querySelector("h2").textContent, a.id));
  const messages = {
    met: "이 공지의 수정 버전 기준을 충족합니다. 다른 취약점과 적용 설정은 별도로 확인하세요.",
    update: "업데이트가 필요합니다. 아래 첫 번째 공지에서 해당 계열의 수정 버전을 확인하세요.",
    upgrade: "기존 계열에는 수정판이 없습니다. 26.0.8 이상으로 이전하세요.",
    unknown: "확인 필요 · 공지의 비교 범위 또는 입력 형식을 벗어났습니다. 공식 공지를 확인하세요."
  };
  select.onchange = () => {
    input.value = "";
    input.placeholder = "예시 " + ({paper:"26.0.7",mail:"2026-12a",mongo:"9.0.2",webmin:"2.680"})[select.value];
    document.querySelector("main").prepend(document.getElementById(select.value));
    result.textContent = "설치된 버전을 입력하세요.";
  };
  input.oninput = () => { result.textContent = "버전을 입력한 뒤 비교 버튼을 누르세요."; };
  document.querySelector("form").onsubmit = event => {
    event.preventDefault();
    result.textContent = messages[compare(select.value, input.value)];
  };
}
if (typeof module !== "undefined") module.exports = compare;

if (typeof document !== "undefined" && document.querySelector("#filter-box")) {
  const search = document.querySelector("#query");
  const tables = [...document.querySelectorAll("#automatic tbody")];
  const updateResults = () => {
    const term = search.value.trim().toLowerCase();
    const counts = tables.map(table => {
      let count = 0;
      for (const row of table.rows) {
        if (row.cells.length < 2) continue;
        const caption = [row.cells[0], row.cells[1]].map(c => c.textContent).join(" ");
        row.hidden = !caption.toLowerCase().includes(term);
        if (!row.hidden) count++;
      }
      return count;
    });
    document.querySelector("#result-count").textContent =
      `표시 중인 자료에서 KEV ${counts[0]}건 · NVD ${counts[1]}건 일치. 검색 결과만으로 안전 여부를 판단할 수 없습니다.`;
  };
  search.addEventListener("input", updateResults);
  document.querySelector("#filter-box").hidden = false;
  updateResults();
}
