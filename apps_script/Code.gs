/**
 * The Gym 웰니스 레터 — 챌린지 인증 백엔드 (Google Apps Script)
 *
 * 하는 일
 *  - 레터 사이트에서 올린 인증(이름·입주사·값·사진)을 이 스프레드시트의 "2027-01 인증" 같은 탭에 한 줄씩 기록합니다.
 *  - 사진은 구글 드라이브의 "TheGym_챌린지_인증사진" 폴더에 저장하고, 시트에는 링크를 남깁니다.
 *  - 입장할 때 받은 회원 정보(이름·입주사·휴대폰·개인정보 동의 시각)를 "회원" 탭에 기록합니다.
 *  - 관리자 화면(사이트의 /admin/)에 회원 목록과 챌린지 현황을 내줍니다. 비밀번호(스크립트 속성 ADMIN_KEY)가 맞을 때만 내줍니다.
 *  - 회원 본인의 진행 상황(누적 거리, 횟수 등)을 사이트에 돌려줍니다. 다른 회원의 정보는 보내지 않습니다.
 *
 * 설치 (처음 한 번)
 *  1. 구글 시트에서 [확장 프로그램] → [Apps Script]를 엽니다.
 *  2. 편집기의 기존 내용을 모두 지우고 이 파일 내용을 통째로 붙여 넣은 뒤 저장합니다.
 *  3. [배포] → [새 배포] → 유형 "웹 앱" → 실행 계정 "나", 액세스 권한 "모든 사용자" → [배포].
 *  4. 나온 "웹 앱 URL"을 레터 담당자에게 전달합니다.
 * 코드를 고친 뒤에는 [배포] → [배포 관리] → 연필 아이콘 → 버전 "새 버전" → [배포] (주소는 그대로 유지됩니다).
 */

const TZ = "Asia/Seoul";
const PHOTO_FOLDER = "TheGym_챌린지_인증사진";

/* 시작일 전에 시험 삼아 올려 볼 수 있게 합니다. 시험 기록은 "확인" 칸에 "시험"으로 표시되고,
   메뉴 [웰니스 레터] → [시험 기록 지우기]로 한꺼번에 지울 수 있습니다. 운영을 시작하면 false로 바꿔도 됩니다. */
const TEST_OPEN = true;

/* 월별 챌린지 설정
   type "sum"   : 올릴 때마다 값을 더합니다 (러닝 누적 거리)
   type "pair"  : 시작값과 최종값을 비교합니다 (체지방량)
   type "count" : 실천한 날 수를 셉니다 (하루 한 번) */
const CHALLENGES = {
  "2027-01": { title: "New Year Running Challenge", type: "sum", unit: "km", goal: 50, start: "2027-01-01", end: "2027-01-25", min: 0.1, max: 60, photo: true },
  "2027-02": { title: "체지방량 2kg 감량 챌린지", type: "pair", unit: "kg", goal: 2, start: "2027-02-01", end: "2027-02-28", min: 1, max: 100, photo: true, kinds: ["시작", "최종"] },
  "2027-03": { title: "TOUCH THE FLOOR!", type: "count", unit: "회", goal: 8, start: "2027-03-01", end: "2027-03-31", photo: false }
};

const HEADER = ["시간", "이름", "입주사", "구분", "값", "사진", "확인", "휴대폰"];
const MEMBER_SHEET = "회원";
const MEMBER_HEADER = ["등록 시간", "이름", "입주사", "휴대폰", "개인정보 동의 시각"];
const MAX_PHOTO_BYTES = 3 * 1024 * 1024;

/* ------------------------------------------------------------------ 공통 */
function today_() { return Utilities.formatDate(new Date(), TZ, "yyyy-MM-dd"); }
function json_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function fail_(msg) { return json_({ ok: false, error: msg }); }

/* 이름·입주사 정리: 앞뒤 공백 제거, 길이 제한, 수식으로 읽히는 첫 글자(= + - @) 제거 */
function clean_(v, max) {
  return String(v == null ? "" : v).replace(/[\u0000-\u001f]/g, " ").trim().replace(/^[=+\-@]+/, "").slice(0, max);
}
/* 휴대폰 번호: 숫자만 남겨 확인하고 010-1234-5678 꼴로 돌려줍니다 (하이픈이 있어야 시트에서 앞자리 0이 지워지지 않습니다) */
function phone_(v) {
  const d = String(v == null ? "" : v).replace(/\D/g, "");
  if (!/^01[016789]\d{7,8}$/.test(d)) return "";
  return d.slice(0, 3) + "-" + d.slice(3, d.length - 4) + "-" + d.slice(-4);
}
/* 성명: 한글 2~5자 또는 영문(띄어쓰기 허용)만 받습니다 */
function validName_(n) {
  return /^[가-힣]{2,5}$/.test(n) || (/^[A-Za-z]+(?:[ .'-]+[A-Za-z]+)*$/.test(n) && n.replace(/[^A-Za-z]/g, "").length >= 2);
}
function key_(name, tenant) { return (name + "|" + tenant).replace(/\s+/g, "").toLowerCase(); }

function sheet_(month) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const name = month + " 인증";
  let sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    sh.getRange(1, 1, 1, HEADER.length).setValues([HEADER]).setFontWeight("bold");
    sh.setFrozenRows(1);
  } else if (!sh.getRange(1, HEADER.length).getValue()) {
    sh.getRange(1, 1, 1, HEADER.length).setValues([HEADER]).setFontWeight("bold");
  }
  return sh;
}

/* 회원 탭에 이 번호가 같은 입주사·이름으로 등록되어 있는지 확인합니다 */
function isMember_(name, tenant, phone) {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(MEMBER_SHEET), ph = phone_(phone);
  if (!sh || sh.getLastRow() < 2 || !ph) return false;
  return sh.getRange(2, 1, sh.getLastRow() - 1, MEMBER_HEADER.length).getValues().some(function (r) {
    return String(r[3]) === ph && key_(String(r[1]), String(r[2])) === key_(name, tenant);
  });
}

/* 입장할 때 받은 회원 정보(이름·입주사·휴대폰·동의 시각)를 "회원" 탭에 기록합니다. 한 번호는 한 회원만 등록됩니다. */
function register_(d) {
  const name = clean_(d.name, 30), tenant = clean_(d.tenant, 40), phone = phone_(d.phone);
  if (!name || !tenant) return fail_("성함과 입주사를 입력해 주세요.");
  if (!validName_(name)) return fail_("성명을 한글 2~5자 또는 영문으로 입력해 주세요.");
  if (!phone) return fail_("휴대폰 번호를 다시 확인해 주세요.");
  const agreed = clean_(d.agreedAt, 30);
  if (!agreed) return fail_("개인정보 수집·이용 동의가 필요합니다.");
  const lock = LockService.getScriptLock();
  try { lock.waitLock(20000); } catch (err) { return fail_("잠시 후 다시 시도해 주세요."); }
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    let sh = ss.getSheetByName(MEMBER_SHEET);
    if (!sh) {
      sh = ss.insertSheet(MEMBER_SHEET);
      sh.getRange(1, 1, 1, MEMBER_HEADER.length).setValues([MEMBER_HEADER]).setFontWeight("bold");
      sh.setFrozenRows(1);
    }
    const row = [new Date(), name, tenant, phone, agreed];
    const n = sh.getLastRow();
    const phones = n > 1 ? sh.getRange(2, 4, n - 1, 1).getValues().map(function (r) { return String(r[0]); }) : [];
    const at = phones.indexOf(phone);
    if (at >= 0) {
      /* 한 번호는 한 회원만: 입주사와 이름이 처음 등록한 것과 같으면 로그인, 다르면 받지 않습니다.
         어느 입주사·이름으로 등록되어 있는지는 알려 주지 않습니다. */
      const cur = sh.getRange(at + 2, 1, 1, MEMBER_HEADER.length).getValues()[0];
      if (key_(String(cur[1]), String(cur[2])) !== key_(name, tenant)) {
        return json_({ ok: false, code: "taken", error: "이미 등록된 휴대폰 번호입니다. 처음 등록하신 입주사와 성명으로 들어와 주세요. 정보 변경은 The Gym 데스크에 문의해 주세요." });
      }
      return json_({ ok: true, existing: true, agreedAt: String(cur[4]) });
    }
    sh.appendRow(row);
    return json_({ ok: true, existing: false, agreedAt: agreed });
  } finally {
    lock.releaseLock();
  }
}

function rows_(month) {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(month + " 인증");
  if (!sh || sh.getLastRow() < 2) return [];
  return sh.getRange(2, 1, sh.getLastRow() - 1, HEADER.length).getValues();
}

function day_(v) { return v instanceof Date ? Utilities.formatDate(v, TZ, "yyyy-MM-dd") : String(v).slice(0, 10); }

/* 한 사람의 진행 상황. 입주사·이름·휴대폰 번호 세 가지가 모두 같은 줄만 본인 기록으로 봅니다
   (같은 입주사에 같은 이름이 있어도 섞이지 않습니다).
   "제외"라고 적힌 줄은 세지 않습니다 (운영자가 "확인" 칸에 직접 적습니다). */
function status_(month, name, tenant, phone) {
  const ch = CHALLENGES[month], k = key_(name, tenant), ph = phone_(phone);
  const mine = rows_(month).filter(function (r) {
    return String(r[6]) !== "제외" && ph && String(r[7]) === ph && key_(String(r[1]), String(r[2])) === k;
  });
  const out = { ok: true, month: month, type: ch.type, unit: ch.unit, goal: ch.goal, count: mine.length };
  if (ch.type === "sum") {
    out.total = Math.round(mine.reduce(function (a, r) { return a + (Number(r[4]) || 0); }, 0) * 10) / 10;
  } else if (ch.type === "pair") {
    mine.forEach(function (r) { if (r[3] === "시작") out.first = Number(r[4]); if (r[3] === "최종") out.last = Number(r[4]); });
  } else {
    const days = {};
    mine.forEach(function (r) { days[day_(r[0])] = 1; });
    out.count = Object.keys(days).length;
    out.today = !!days[today_()];
  }
  standing_(month, ch, ph, k, out);
  return out;
}

/* 참여 회원 수와 내 순위. 다른 회원의 이름이나 기록은 내보내지 않습니다.
   sum(누적 거리)·count(실천 일수)는 순위와 앞 순위까지의 차이를, pair(체지방량)는 참여 회원 수만 알려 줍니다. */
function standing_(month, ch, ph, k, out) {
  const by = {};
  rows_(month).forEach(function (r) {
    if (String(r[6]) === "제외" || !String(r[7])) return;
    const id = String(r[7]) + "|" + key_(String(r[1]), String(r[2]));
    if (!by[id]) by[id] = { sum: 0, days: {} };
    by[id].sum += Number(r[4]) || 0;
    by[id].days[day_(r[0])] = 1;
  });
  const ids = Object.keys(by);
  out.riders = ids.length;
  const me = by[ph + "|" + k];
  if (!me || ch.type === "pair") return;
  const score = function (o) { return ch.type === "sum" ? Math.round(o.sum * 10) / 10 : Object.keys(o.days).length; };
  const mine = score(me);
  let rank = 1, next = null;
  ids.forEach(function (id) { const v = score(by[id]); if (v > mine) { rank++; if (next === null || v < next) next = v; } });
  out.rank = rank;
  out.gap = next === null ? 0 : Math.round((next - mine) * 10) / 10;
}

/* ------------------------------------------------------------------ 이달의 퀴즈
   레터의 [이달의 퀴즈] 답을 "YYYY-MM 퀴즈" 탭에 회원당 한 번 기록합니다. 정답은 tools/build.py 의 QUIZ 와 같아야 합니다. */
const QUIZ_ANSWERS = { "2027-01": "150~300분", "2027-02": "꿀·시럽과 같은 당류", "2027-03": "정적 스트레칭" };
const QUIZ_HEADER = ["시간", "이름", "입주사", "휴대폰", "고른 답", "정답 여부"];
function quiz_(d) {
  const right = QUIZ_ANSWERS[d.issue];
  if (!right) return fail_("알 수 없는 퀴즈입니다.");
  const name = clean_(d.name, 30), tenant = clean_(d.tenant, 40), ph = phone_(d.phone), answer = clean_(d.answer, 40);
  if (!name || !tenant || !ph || !answer) return fail_("회원 정보가 필요합니다.");
  if (!isMember_(name, tenant, d.phone)) return fail_("회원 등록이 확인되지 않습니다.");
  const lock = LockService.getScriptLock();
  try { lock.waitLock(20000); } catch (err) { return fail_("잠시 후 다시 시도해 주세요."); }
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet(), tab = d.issue + " 퀴즈";
    let sh = ss.getSheetByName(tab);
    if (!sh) { sh = ss.insertSheet(tab); sh.appendRow(QUIZ_HEADER); sh.setFrozenRows(1); }
    const rows = sh.getLastRow() > 1 ? sh.getRange(2, 1, sh.getLastRow() - 1, QUIZ_HEADER.length).getValues() : [];
    const k = key_(name, tenant);
    const had = rows.some(function (r) { return String(r[3]) === ph && key_(String(r[1]), String(r[2])) === k; });
    if (!had) sh.appendRow([new Date(), name, tenant, ph, answer, answer === right ? "정답" : "오답"]);
    return json_({ ok: true, correct: answer === right, already: had });
  } finally {
    lock.releaseLock();
  }
}

/* ------------------------------------------------------------------ 웹 앱 */
function doGet(e) {
  const p = (e && e.parameter) || {};
  if (p.action !== "status") return json_({ ok: true, service: "thegym-wellness-letter" });
  if (!CHALLENGES[p.month]) return fail_("알 수 없는 챌린지입니다.");
  const name = clean_(p.name, 30), tenant = clean_(p.tenant, 40);
  if (!name || !tenant) return fail_("성함과 입주사가 필요합니다.");
  if (!phone_(p.phone)) return fail_("휴대폰 번호가 필요합니다.");
  return json_(status_(p.month, name, tenant, p.phone));
}

function doPost(e) {
  let d;
  try { d = JSON.parse(e.postData.contents); } catch (err) { return fail_("요청을 읽지 못했습니다."); }
  if (d.action === "register") return register_(d);
  if (d.action === "admin") return admin_(d);
  if (d.action === "quiz") return quiz_(d);
  const ch = CHALLENGES[d.month];
  if (!ch) return fail_("알 수 없는 챌린지입니다.");

  const name = clean_(d.name, 30), tenant = clean_(d.tenant, 40);
  if (!name || !tenant) return fail_("성함과 입주사를 입력해 주세요.");
  if (!phone_(d.phone)) return fail_("회원 정보가 필요합니다. 로그아웃한 뒤 다시 들어와 주세요.");
  if (!isMember_(name, tenant, d.phone)) return fail_("회원 등록이 확인되지 않습니다. 로그아웃한 뒤 처음 등록하신 정보로 다시 들어와 주세요.");

  const t = today_();
  let mark = "";
  if (t > ch.end) return fail_("챌린지 인증 기간이 끝났습니다.");
  if (t < ch.start) {
    if (!TEST_OPEN) return fail_("챌린지는 " + ch.start + "부터 시작합니다.");
    mark = "시험";
  }

  let kind = "", value = "";
  if (ch.type !== "count") {
    value = Math.round(Number(d.value) * 10) / 10;
    if (!isFinite(value) || value < ch.min || value > ch.max) return fail_("값을 다시 확인해 주세요. (" + ch.min + "–" + ch.max + " " + ch.unit + ")");
  }
  if (ch.type === "pair") {
    kind = String(d.kind || "");
    if (ch.kinds.indexOf(kind) < 0) return fail_("시작 측정인지 최종 측정인지 골라 주세요.");
  }

  let bytes = null;
  if (d.photo) {
    const m = /^data:image\/(jpeg|png);base64,(.+)$/.exec(String(d.photo));
    if (!m) return fail_("사진 형식을 읽지 못했습니다.");
    bytes = Utilities.base64Decode(m[2]);
    if (bytes.length > MAX_PHOTO_BYTES) return fail_("사진이 너무 큽니다.");
  } else if (ch.photo) {
    return fail_("인증 사진을 올려 주세요.");
  }

  const lock = LockService.getScriptLock();
  try { lock.waitLock(20000); } catch (err) { return fail_("잠시 후 다시 시도해 주세요."); }
  try {
    /* 같은 기록이 두 번 오면(연결이 끊겨 다시 보낸 경우) 한 번만 적습니다. */
    const cache = CacheService.getScriptCache(), ck = d.key ? "cert:" + String(d.key).slice(0, 40) : "";
    if (ck && cache.get(ck)) return json_(status_(d.month, name, tenant, d.phone));
    if (ch.type === "count" && status_(d.month, name, tenant, d.phone).today) return fail_("오늘은 이미 체크하셨습니다. 내일 또 만나요.");

    let link = "";
    if (bytes) {
      const it = DriveApp.getFoldersByName(PHOTO_FOLDER);
      const root = it.hasNext() ? it.next() : DriveApp.createFolder(PHOTO_FOLDER);
      const sub = root.getFoldersByName(d.month);
      const folder = sub.hasNext() ? sub.next() : root.createFolder(d.month);
      const stamp = Utilities.formatDate(new Date(), TZ, "yyyyMMdd_HHmmss");
      const safe = (tenant + "_" + name).replace(/[\\/:*?"<>|]/g, "");
      link = folder.createFile(Utilities.newBlob(bytes, "image/jpeg", d.month + "_" + safe + "_" + stamp + ".jpg")).getUrl();
    }
    sheet_(d.month).appendRow([new Date(), name, tenant, kind, value, link, mark, phone_(d.phone)]);
    SpreadsheetApp.flush();
    if (ck) cache.put(ck, "1", 21600);
    return json_(status_(d.month, name, tenant, d.phone));
  } finally {
    lock.releaseLock();
  }
}

/* ------------------------------------------------------------------ 시트 메뉴 (운영자용) */
function onOpen() {
  SpreadsheetApp.getUi().createMenu("웰니스 레터")
    .addItem("요약 만들기", "buildSummaries")
    .addItem("시험 기록 지우기", "clearTestRows")
    .addToUi();
}

/* 한 달 챌린지를 사람별로 정리합니다 (입주사·이름·휴대폰이 같으면 한 사람). 시트 요약 탭과 관리자 화면이 함께 씁니다. */
function summarize_(month) {
  const ch = CHALLENGES[month], rows = rows_(month).filter(function (r) { return String(r[6]) !== "제외"; });
  const by = {};
  rows.forEach(function (r) {
    const k = key_(String(r[1]), String(r[2])) + "|" + String(r[7]);
    const p = by[k] || (by[k] = { name: r[1], tenant: r[2], phone: String(r[7]), n: 0, total: 0, first: "", last: "", days: {} });
    p.n++; p.total += Number(r[4]) || 0; p.days[day_(r[0])] = 1;
    if (r[3] === "시작") p.first = Number(r[4]);
    if (r[3] === "최종") p.last = Number(r[4]);
  });
  let head, out;
  const people = Object.keys(by).map(function (k) { return by[k]; });
  if (ch.type === "sum") {
    head = ["순위", "이름", "입주사", "휴대폰", "인증 횟수", "누적 " + ch.unit, "달성"];
    people.sort(function (a, b) { return b.total - a.total; });
    out = people.map(function (p, i) { const t = Math.round(p.total * 10) / 10; return [i + 1, p.name, p.tenant, p.phone, p.n, t, t >= ch.goal ? "완주" : ""]; });
  } else if (ch.type === "pair") {
    head = ["이름", "입주사", "휴대폰", "시작 " + ch.unit, "최종 " + ch.unit, "변화", "달성"];
    out = people.map(function (p) {
      const diff = p.first !== "" && p.last !== "" ? Math.round((p.last - p.first) * 10) / 10 : "";
      return [p.name, p.tenant, p.phone, p.first, p.last, diff, diff !== "" && -diff >= ch.goal ? "달성" : ""];
    });
  } else {
    head = ["이름", "입주사", "휴대폰", "실천 일수", "달성"];
    out = people.map(function (p) { const n = Object.keys(p.days).length; return [p.name, p.tenant, p.phone, n, n >= ch.goal ? "달성" : ""]; });
    out.sort(function (a, b) { return b[3] - a[3]; });
  }
  return { head: head, rows: out, count: rows.length };
}

/* 월별 "요약" 탭을 새로 만듭니다: 사람마다 한 줄, 달성 여부 포함 */
function buildSummaries() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  Object.keys(CHALLENGES).forEach(function (month) {
    const sum = summarize_(month);
    if (!sum.count) return;
    const name = month + " 요약";
    const sh = ss.getSheetByName(name) || ss.insertSheet(name);
    sh.clearContents();
    sh.getRange(1, 1, 1, sum.head.length).setValues([sum.head]).setFontWeight("bold");
    if (sum.rows.length) sh.getRange(2, 1, sum.rows.length, sum.head.length).setValues(sum.rows);
    sh.setFrozenRows(1);
  });
  SpreadsheetApp.getUi().alert("요약 탭을 새로 만들었습니다.");
}

/* ------------------------------------------------------------------ 관리자 화면
   비밀번호는 코드에 적지 않습니다. Apps Script 편집기의 [프로젝트 설정] → [스크립트 속성]에
   속성 ADMIN_KEY 를 만들고 값에 비밀번호(8자 이상)를 적어 두세요. 그 구글 계정으로 로그인한 사람만 볼 수 있습니다.
   5번 틀리면 10분 동안 잠깁니다. */
function stamp_(v) { return v instanceof Date ? Utilities.formatDate(v, TZ, "yyyy-MM-dd HH:mm") : String(v); }

function admin_(d) {
  const key = PropertiesService.getScriptProperties().getProperty("ADMIN_KEY");
  if (!key || key.length < 8) return fail_("관리자 비밀번호가 아직 설정되지 않았습니다. (스크립트 속성 ADMIN_KEY, 8자 이상)");
  const cache = CacheService.getScriptCache(), fails = Number(cache.get("admin_fails") || 0);
  if (fails >= 5) return fail_("여러 번 틀려 잠시 잠겼습니다. 10분 뒤에 다시 시도해 주세요.");
  if (String(d.key || "") !== key) {
    cache.put("admin_fails", String(fails + 1), 600);
    return fail_("비밀번호가 맞지 않습니다.");
  }
  cache.remove("admin_fails");

  const ss = SpreadsheetApp.getActiveSpreadsheet(), msh = ss.getSheetByName(MEMBER_SHEET);
  const members = msh && msh.getLastRow() > 1
    ? msh.getRange(2, 1, msh.getLastRow() - 1, MEMBER_HEADER.length).getValues().map(function (r) { return [stamp_(r[0]), String(r[1]), String(r[2]), String(r[3])]; })
    : [];
  const months = {};
  Object.keys(CHALLENGES).forEach(function (month) {
    const sum = summarize_(month), rows = rows_(month);
    months[month] = {
      title: CHALLENGES[month].title, head: sum.head, rows: sum.rows, count: rows.length,
      recent: rows.slice(-50).reverse().map(function (r) { return [stamp_(r[0]), String(r[1]), String(r[2]), String(r[3]), r[4], String(r[5]), String(r[6]), String(r[7])]; })
    };
  });
  return json_({ ok: true, at: stamp_(new Date()), members: members, months: months });
}

/* "확인" 칸이 "시험"인 줄을 모두 지웁니다 (사진 파일은 드라이브에 남습니다) */
function clearTestRows() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let n = 0;
  Object.keys(CHALLENGES).forEach(function (month) {
    const sh = ss.getSheetByName(month + " 인증");
    if (!sh) return;
    for (let r = sh.getLastRow(); r >= 2; r--) {
      if (String(sh.getRange(r, 7).getValue()) === "시험") { sh.deleteRow(r); n++; }
    }
  });
  SpreadsheetApp.getUi().alert("시험 기록 " + n + "건을 지웠습니다.");
}
