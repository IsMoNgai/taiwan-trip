// 行程選擇。先改下面這幾行，再部署。第一次打開部署後的連結時，會自動建立 Google 表格和試算表。
// 網站只會讀到總數，讀不到誰選了什麼。
const TITLE = '某某行程選擇';
const NAMES = ['名字一', '名字二', '名字三'];             // 和網頁下拉選單的寫法完全一樣
const ROUTES = ['路線甲', '路線乙'];                       // 和網頁 RT 的名稱一樣；沒有路線投票就寫 []
const Q_NAME = '你是誰？', Q_ROUTE = '路線', Q_PICKS = '我的選擇（已自動填好，不用改）';
const SITE = 'https://帳戶.github.io/專案/';

function doGet(e) {
  const p = (e && e.parameter) || {};
  const cfg = setup_();
  if (p.data !== '1') {
    return HtmlService.createHtmlOutput(
      '<meta name="viewport" content="width=device-width"><h2>設定完成</h2><p>把這一頁的網址傳給 Claude 就可以。</p>');
  }
  const json = JSON.stringify(Object.assign({ form: cfg.form, ids: cfg.ids }, tally_(cfg)));
  if (/^[A-Za-z_]\w{0,40}$/.test(p.callback || '')) {
    return ContentService.createTextOutput(p.callback + '(' + json + ')').setMimeType(ContentService.MimeType.JAVASCRIPT);
  }
  return ContentService.createTextOutput(json).setMimeType(ContentService.MimeType.JSON);
}

// 只在第一次執行時建立表格和試算表，之後直接用同一份
function setup_() {
  const props = PropertiesService.getScriptProperties();
  const read = () => JSON.parse(props.getProperty('cfg') || 'null');
  if (read()) return read();
  const lock = LockService.getScriptLock();
  lock.waitLock(60000);
  try {
    if (read()) return read();
    const form = FormApp.create(TITLE, true);
    form.setDescription('你在網站選好的都已經填在下面。直接按最下面的「提交」就可以，不用登入。同一個名字再提交一次，會取代上一次。')
      .setCollectEmail(false)
      .setShowLinkToRespondAgain(false)
      .setConfirmationMessage('收到，謝謝！回到網站可以看統計：' + SITE);
    const name = form.addListItem().setTitle(Q_NAME).setChoiceValues(NAMES).setRequired(true);
    const route = ROUTES.length ? form.addMultipleChoiceItem().setTitle(Q_ROUTE).setChoiceValues(ROUTES) : null;
    const picks = form.addParagraphTextItem().setTitle(Q_PICKS);
    const ss = SpreadsheetApp.create(TITLE + '（回覆和統計）');
    form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
    const sample = form.createResponse().withItemResponse(name.createResponse(NAMES[0]));
    if (route) sample.withItemResponse(route.createResponse(ROUTES[0]));
    const url = sample.withItemResponse(picks.createResponse('x')).toPrefilledUrl();
    const ids = (url.match(/entry\.\d+/g) || []);
    if (!route) ids.splice(1, 0, '');   // 網頁固定用三格：名字、路線、選擇
    if (ids.length !== 3) throw new Error('讀不到表格欄位：' + url);
    const cfg = { sheet: ss.getId(), form: url.split('?')[0], ids: ids };
    props.setProperty('cfg', JSON.stringify(cfg));
    return cfg;
  } finally {
    lock.releaseLock();
  }
}

// 每個名字只計最新一次。在試算表刪除一行，那次提交就不計。
function tally_(cfg) {
  const ss = SpreadsheetApp.openById(cfg.sheet);
  const sheet = ss.getSheets().find(s => s.getFormUrl());
  const rows = sheet ? sheet.getDataRange().getValues() : [];
  const head = rows.shift() || [];
  const col = t => head.indexOf(t);
  const latest = {};
  rows.filter(r => NAMES.includes(r[col(Q_NAME)]))
    .sort((a, b) => new Date(a[0]) - new Date(b[0]))
    .forEach(r => { latest[r[col(Q_NAME)]] = { route: r[col(Q_ROUTE)], picks: parse_(r[col(Q_PICKS)]) }; });

  const people = Object.keys(latest), routes = {}, stops = {};
  ROUTES.forEach(r => { routes[r] = people.filter(n => latest[n].route === r).length; });
  people.forEach(n => Object.keys(latest[n].picks).forEach(k => {
    stops[k] = stops[k] || [0, 0];
    stops[k][latest[n].picks[k]]++;
  }));
  const out = { n: people.length, routes: routes, stops: stops };
  report_(ss, out, latest);
  return out;
}

// 讀網站填好的文字，變成 {'日期|景點': 0（想去）或 1（不想去）}
function parse_(text) {
  const out = Object.create(null);
  let kind = -1, day = '';
  String(text || '').split(/\r?\n/).slice(0, 200).forEach(raw => {
    const l = raw.trim().slice(0, 80);
    if (l === '【想去】') { kind = 0; day = ''; }
    else if (l === '【不想去】') { kind = 1; day = ''; }
    else if (!l || kind < 0 || l[0] === '（') return;
    else if (l[0] === '・') out[day + '|' + l.slice(1).replace(/^\d\d:\d\d /, '').trim()] = kind;
    else day = l;
  });
  return out;
}

// 給主人看的「統計」分頁，有變化時才重寫
function report_(ss, out, latest) {
  const rows = [['已提交人數', out.n, ''], ['', '', ''], [Q_ROUTE, '票數', '誰']];
  ROUTES.forEach(r => rows.push([r, out.routes[r], Object.keys(latest).filter(n => latest[n].route === r).join('、')]));
  rows.push(['', '', ''], ['景點', '想去', '不想去']);
  Object.keys(out.stops).sort().forEach(k => rows.push([k.replace('|', ' '), out.stops[k][0], out.stops[k][1]]));
  const safe = rows.map(r => r.map(v => /^[=+\-@']/.test(v) ? "'" + v : v));
  const props = PropertiesService.getScriptProperties();
  const mark = Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.MD5, JSON.stringify(safe), Utilities.Charset.UTF_8));
  if (props.getProperty('mark') === mark) return;
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return;
  try {
    const s = ss.getSheetByName('統計') || ss.insertSheet('統計');
    s.clearContents();
    s.getRange(1, 1, safe.length, 3).setValues(safe);
    props.setProperty('mark', mark);
  } finally {
    lock.releaseLock();
  }
}
