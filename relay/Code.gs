/**
 * Receives stop choices from the trip page and starts the GitHub workflow
 * that writes them to CHOICES.md.
 *
 * Script properties (Project Settings > Script Properties), never in this file:
 *   GITHUB_TOKEN  fine-grained token for this one repository, "Actions: read and write" only
 *   PASSCODE      the code Mo gives to Cyrus
 */
const WORKFLOW_URL = 'https://api.github.com/repos/IsMoNgai/taiwan-trip/actions/workflows/log-choices.yml/dispatches';
const MAX_BYTES = 8000;
const MAX_PER_DAY = 30;
const MAX_WRONG_PER_HOUR = 20;

function doPost(e) {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(10000)) return reply({ error: 'limit' });
  try {
    const raw = (e && e.postData && e.postData.contents) || '';
    if (!raw || raw.length > MAX_BYTES) return reply({ error: 'size' });
    let data;
    try { data = JSON.parse(raw); } catch (err) { return reply({ error: 'format' }); }
    if (!data || typeof data.choices !== 'string') return reply({ error: 'format' });

    const props = PropertiesService.getScriptProperties();
    const passcode = props.getProperty('PASSCODE');
    const token = props.getProperty('GITHUB_TOKEN');
    if (!passcode || !token) return reply({ error: 'setup' });

    const now = new Date().toISOString();
    if (used(props, 'WRONG', now.slice(0, 13)) >= MAX_WRONG_PER_HOUR) return reply({ error: 'limit' });
    if (data.code !== passcode) {
      count(props, 'WRONG', now.slice(0, 13));
      return reply({ error: 'code' });
    }
    if (used(props, 'SENT', now.slice(0, 10)) >= MAX_PER_DAY) return reply({ error: 'limit' });

    const res = UrlFetchApp.fetch(WORKFLOW_URL, {
      method: 'post',
      contentType: 'application/json',
      headers: { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json' },
      payload: JSON.stringify({ ref: 'main', inputs: { choices: data.choices } }),
      muteHttpExceptions: true,
    });
    const status = res.getResponseCode();
    if (status < 200 || status > 299) {
      console.error('GitHub answered ' + status);
      return reply({ error: 'github' });
    }
    count(props, 'SENT', now.slice(0, 10));
    return reply({ ok: true });
  } finally {
    lock.releaseLock();
  }
}

/** Run once from the editor: asks for permission and checks the two properties. */
function checkSetup() {
  const props = PropertiesService.getScriptProperties();
  if (!props.getProperty('PASSCODE')) throw new Error('PASSCODE is missing');
  const token = props.getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('GITHUB_TOKEN is missing');
  const res = UrlFetchApp.fetch(WORKFLOW_URL.replace('/dispatches', ''), {
    headers: { Authorization: 'Bearer ' + token },
    muteHttpExceptions: true,
  });
  console.log(res.getResponseCode() === 200 ? 'OK' : 'GitHub answered ' + res.getResponseCode());
}

// Counters are kept as "period|count", so an old period starts again at zero.
function used(props, name, period) {
  const parts = (props.getProperty('COUNT_' + name) || '').split('|');
  return parts[0] === period ? Number(parts[1]) : 0;
}

function count(props, name, period) {
  props.setProperty('COUNT_' + name, period + '|' + (used(props, name, period) + 1));
}

function reply(body) {
  return ContentService.createTextOutput(JSON.stringify(body)).setMimeType(ContentService.MimeType.JSON);
}
