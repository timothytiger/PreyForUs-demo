// Google Apps Script - paste into Extensions > Apps Script in your Google Sheet, then Deploy > New deployment > Web app, Execute as: Me, Who has access: Anyone
// Copy the Web app URL into Streamlit Secrets as INSIGHT_WEBAPP_URL
function doPost(e){
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  if(sh.getLastRow()==0) sh.appendRow(["ts","character","chapter","topics","gist","user_words","anna_words","model","reviewed"]);
  var d = JSON.parse(e.postData.contents);
  sh.appendRow([d.ts||"", d.character||"", d.chapter||"", (d.topics||[]).join(", "), d.gist||"", d.user_words||0, d.anna_words||0, d.model||"", false]);
  return ContentService.createTextOutput(JSON.stringify({ok:true}));
}
function doGet(e){
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  var vals = sh.getDataRange().getValues();
  if(vals.length<=1) return ContentService.createTextOutput("[]").setMimeType(ContentService.MimeType.JSON);
  var head = vals[0], out=[];
  for(var i=1;i<vals.length;i++){
    var o={}; for(var j=0;j<head.length;j++) o[head[j]]=vals[i][j];
    o.topics = String(o.topics||"").split(",").map(function(s){return s.trim()}).filter(Boolean);
    out.push(o);
  }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}
