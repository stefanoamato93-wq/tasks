// Tasks app - email alerts. Runs in Google Apps Script (script.google.com),
// account stefanoamato93@gmail.com, every 5 min via a time trigger.
// First time: pick "setup" in the toolbar and press Esegui (Run).
// A task with alert "HH:MM" that is not done by then on its due day (Europe/Rome)
// gets one mail. alertSent = the due day already mailed. Undated tasks = due every day.

const DB = "https://groceries-d6616-default-rtdb.europe-west1.firebasedatabase.app/taskApp/tasks";
const APP = "https://stefanoamato93-wq.github.io/tasks/";
const TO = "stefanoamato93@gmail.com";
const MO = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];

function setup() {
  ScriptApp.getProjectTriggers()
    .filter(t => t.getHandlerFunction() === "checkAlerts")
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger("checkAlerts").timeBased().everyMinutes(5).create();
  checkAlerts();
}

function dueDay(due) {
  if (!due) return null;
  const s = String(due).trim();
  let m = s.match(/^(\d{4})-(\d{2})-(\d{2})/);
  if (m) return m[1] + "-" + m[2] + "-" + m[3];
  m = s.match(/^(\d{1,2}) (\w{3})\w* (\d{4})/);
  if (m && MO.indexOf(m[2].toLowerCase()) >= 0)
    return m[3] + "-" + ("0" + (MO.indexOf(m[2].toLowerCase()) + 1)).slice(-2) + "-" + ("0" + m[1]).slice(-2);
  return null;
}

function checkAlerts() {
  const now = new Date();
  const today = Utilities.formatDate(now, "Europe/Rome", "yyyy-MM-dd");
  const hhmm = Utilities.formatDate(now, "Europe/Rome", "HH:mm");
  const tasks = JSON.parse(UrlFetchApp.fetch(DB + ".json").getContentText()) || {};
  Object.keys(tasks).forEach(id => {
    const t = tasks[id];
    if (!t || typeof t !== "object" || t.done || !t.alert) return;
    const day = dueDay(t.due) || today;
    if (t.alertSent === day) return;
    if (day > today || (day === today && hhmm < t.alert)) return;
    MailApp.sendEmail(TO, "Task non fatta: " + (t.title || ""),
      "Non hai ancora completato: " + (t.title || "") + "\n" +
      "Categoria: " + (t.list || "Inbox") + "\n" +
      "Scadenza: " + day + ", avviso alle " + t.alert + "\n\n" + APP);
    UrlFetchApp.fetch(DB + "/" + id + ".json", {
      method: "patch", contentType: "application/json",
      payload: JSON.stringify({ alertSent: day })
    });
  });
}
