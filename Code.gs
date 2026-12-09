/**
 * Gym Log backend. Bound to a Google Sheet; stores one row per logged exercise
 * (or per skipped muscle group) on a tab named "Log".
 * Deploy: Extensions > Apps Script > paste this > Deploy > New deployment >
 *   Web app, Execute as: Me, Who has access: Anyone.
 */
var SHEET_NAME = 'Log';
var HEADERS = ['id', 'date', 'muscle', 'exercise', 'sets', 'weight', 'skipped', 'ts'];

function sheet_() {
  var ss = SpreadsheetApp.getActive();
  var sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) {
    sh = ss.insertSheet(SHEET_NAME);
    sh.appendRow(HEADERS);
    sh.setFrozenRows(1);
    sh.getRange('A:A').setNumberFormat('@');
    sh.getRange('B:B').setNumberFormat('@');
  }
  return sh;
}

function out_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function dateStr_(v) {
  if (Object.prototype.toString.call(v) === '[object Date]') {
    return Utilities.formatDate(v, Session.getScriptTimeZone(), 'yyyy-MM-dd');
  }
  return String(v);
}

function doGet(e) {
  var sh = sheet_();
  var last = sh.getLastRow();
  var entries = [];
  if (last > 1) {
    var rows = sh.getRange(2, 1, last - 1, HEADERS.length).getValues();
    rows.forEach(function (r) {
      if (!r[0]) return;
      entries.push({
        id: String(r[0]), date: dateStr_(r[1]), muscle: String(r[2]), exercise: String(r[3]),
        sets: r[4] === '' ? null : Number(r[4]), weight: r[5] === '' ? null : Number(r[5]),
        skipped: r[6] === true || String(r[6]).toUpperCase() === 'TRUE', ts: Number(r[7]) || 0
      });
    });
  }
  return out_({ ok: true, entries: entries });
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var body = JSON.parse(e.postData.contents);
    var sh = sheet_();
    var last = sh.getLastRow();
    var ids = last > 1 ? sh.getRange(2, 1, last - 1, 1).getValues().map(function (r) { return String(r[0]); }) : [];

    if (body.action === 'delete') {
      var i = ids.indexOf(String(body.id));
      if (i >= 0) sh.deleteRow(i + 2);
      return out_({ ok: true });
    }
    if (body.action === 'upsert') {
      var en = body.entry;
      var row = [en.id, en.date, en.muscle, en.exercise || '',
        en.sets == null ? '' : en.sets, en.weight == null ? '' : en.weight,
        !!en.skipped, en.ts || Date.now()];
      var idx = ids.indexOf(String(en.id));
      if (idx >= 0) {
        sh.getRange(idx + 2, 1, 1, HEADERS.length).setValues([row]);
      } else {
        sh.getRange(last + 1, 1, 1, HEADERS.length).setNumberFormat('@').setValues([row]);
        sh.getRange(last + 1, 5, 1, 2).setNumberFormat('General');
      }
      return out_({ ok: true });
    }
    return out_({ ok: false, error: 'unknown action' });
  } catch (err) {
    return out_({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}
