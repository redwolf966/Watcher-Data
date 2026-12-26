"use strict";
const $ = selector => document.querySelector(selector);
const names = {
  netflix: ["Netflix", "N", "#a6efc2"],
  shahid: ["Shahid", "SH", "#ffc878"],
  starzplay: ["STARZPLAY", "S", "#75c7eb"],
  amazon: ["Prime Video", "PV", "#c7aaed"],
  tod: ["TOD", "T", "#ff9681"]
};
const formats = {texts:"Titles and descriptions", arabic:"Arabic candidates", full:"Full catalog", index:"Title index", sqlite:"SQLite database", changes:"Change log"};
let local = false;
const number = n => Number.isSafeInteger(n) ? n.toLocaleString("en-US") : "—";
const date = value => value && Number.isFinite(Date.parse(value)) ?
  new Date(value).toLocaleDateString("en-GB", {timeZone:"UTC", day:"numeric", month:"short", year:"numeric"}) : "Unknown date";

function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function svg(tag, attrs) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [attr,value] of Object.entries(attrs)) node.setAttribute(attr, value);
  return node;
}
async function json(path) {
  const response = await fetch(path, {cache:"no-store"});
  if (!response.ok) throw new Error("Unavailable");
  if (path === "../manifest.json") local = response.headers.get("X-Watcher-Downloads") === "local";
  return response.json();
}
let platforms, keys;
function overview(doc) {
  $("#date").textContent = "Snapshot · " + date(doc.publishedAt) + " · " + doc.version;
  const sum = key => keys.reduce((total, id) => total + platforms[id][key], 0);
  const titles = sum("titles");
  for (const [label,value] of [["Titles",titles],["Series",sum("series")],["Seasons",sum("seasons")],["Episode records",sum("episodes")]]) {
    const group = el("div");
    group.append(el("dt",label), el("dd",number(value)));
    $("#totals").append(group);
  }
  if (!titles) return;
  let offset = 0;
  for (const id of keys) {
    const [name,,color] = names[id];
    const pct = 100 * platforms[id].titles / titles;
    $("#rings").append(svg("circle", {cx:55,cy:55,r:44,fill:"none",stroke:color,
      "stroke-width":17,pathLength:100,"stroke-dasharray":pct+" 100","stroke-dashoffset":-offset}));
    offset += pct;
    const item = el("li",name);
    const dot = svg("svg", {width:9,height:9,"aria-hidden":"true"});
    dot.append(svg("circle",{cx:4.5,cy:4.5,r:4.5,fill:color}));
    item.prepend(dot);
    item.append(el("span",pct.toFixed(1)+"%"));
    $("#legend").append(item);
  }
  $("#chart").hidden = false;
}
function row(table, values) {
  const tr = el("tr");
  const heads = $(table).querySelectorAll("th");
  values.forEach((value,i) => {
    const td = el("td");
    if (i && heads[i].textContent !== "Files") td.dataset.label = heads[i].textContent;
    td.append(value);
    tr.append(td);
  });
  $(table+" tbody").append(tr);
}
function catalogs() {
  for (const id of keys) {
    const p = platforms[id];
    const [name,mark] = names[id];
    const brand = el("span",name,"provider");
    const icon = el("span",mark,"mark "+id);
    icon.setAttribute("aria-hidden","true");
    brand.prepend(icon);
    const link = el("a","Files ↓");
    link.href = "#downloads";
    link.setAttribute("aria-label",name+" files");
    link.onclick = () => {
      $("#filesFor").value = id;
      downloads();
    };
    const freshness = p.freshness || "unknown";
    row("#stats", [brand, ...["titles","movies","series","seasons","episodes"].map(k=>number(p[k])),
      p.languages.join(", ") || "Unknown", el("span",freshness,"badge "+freshness), link]);
    row("#changes", [name,...["added","updated","delisted","restored"].map(k=>number(p.changes?.[k]))]);
    for (const select of [$("#filesFor"),$("#provider")]) select.add(new Option(name,id));
  }
}
function downloads() {
  const p = platforms[$("#filesFor").value];
  $("#version").textContent = "Version " + p.version + " · Last verification · " + date(p.verifiedAt);
  $("#files").replaceChildren();
  $("#access").textContent = local ? "Files are served from this local preview." : "Downloads use the verified version of each file on GitHub Releases.";
  for (const [key,label] of Object.entries(formats)) {
    const file = p.files[key];
    if (!file) continue;
    const li = el("li"), info = el("div"), digest = el("details");
    digest.append(el("summary","SHA-256"), el("code",file.sha256));
    info.append(el("strong",label), el("p",file.name+" · "+number(file.bytes)+" bytes · "+file.version), digest);
    const button = el("a","Download ↓","outlined");
    button.setAttribute("aria-label","Download "+label);
    if ([file.name,file.version].every(part => typeof part === "string" && /^[a-z0-9][a-z0-9._-]*$/i.test(part))) {
      button.href = local ? "../downloads/"+file.name :
        "https://github.com/redwolf966/Watcher-Data/releases/download/"+file.version+"/"+file.name;
      if (local) button.download = file.name;
      button.rel = "noreferrer";
      li.append(info,button);
    } else li.append(info,el("span","Unavailable"));
    $("#files").append(li);
  }
}

// Index titles once, on demand. Provider IDs always remain strings.
const indexes = new Map();
const normalize = text => text.toLowerCase().normalize("NFD").replace(/[\p{M}ـ]/gu, "").normalize("NFC");
function index(id) {
  if (!indexes.has(id)) {
    const job = json("../platforms/"+id+"/index.json").then(rows => {
      if (rows.length !== platforms[id].titles) throw new Error("Index count mismatch");
      return rows.map(row => {
        if (typeof row.id !== "string") throw new Error("Invalid ID");
        const titles = [...new Set([row.titles.en,...Object.values(row.titles)].filter(Boolean))];
        const terms = titles.map(normalize);
        terms.push(row.id.toLowerCase());
        return {row, titles, terms, id};
      });
    }).catch(error => { indexes.delete(id); throw error; });
    indexes.set(id,job);
  }
  return indexes.get(id);
}
let timer, request = 0, matches = [], shown = 0;
function more() {
  for (const {row,titles,id} of matches.slice(shown,shown+20)) {
    const li = el("li"), info = el("div"), label = el("strong",titles[0] || "Untitled");
    label.dir = "auto";
    info.append(label);
    if (titles.length>1) {
      const other = el("p");
      for (const title of titles.slice(1)) {
        if (other.childNodes.length) other.append(" · ");
        other.append(el("bdi",title));
      }
      info.append(other);
    }
    info.append(el("p",[names[id][0], row.year, row.type,
      row.episodeCount ? number(row.episodeCount)+" episodes" : null].filter(Boolean).join(" · ")));
    li.append(info,el("code",row.id));
    $("#results").append(li);
    shown++;
  }
  $("#more").hidden = shown >= matches.length;
}
function search() {
  clearTimeout(timer);
  const token = ++request;
  const query = normalize($("#term").value.trim());
  const selected = $("#provider").value;
  $("#results").replaceChildren();
  $("#more").hidden = true;
  $("#reset").hidden = !query && !selected;
  $("#status").textContent = "";
  if (!query && !selected) return;
  $("#status").textContent = "Searching local indexes…";
  timer = setTimeout(async () => {
    const scope = selected ? [selected] : keys;
    const loaded = await Promise.allSettled(scope.map(index));
    if (token !== request) return;
    const exact = [], partial = [], unavailable = [];
    loaded.forEach((result,i) => {
      if (result.status !== "fulfilled") unavailable.push(names[scope[i]][0]);
      else for (const work of result.value) {
        if (work.terms.includes(query)) exact.push(work);
        else if (!query || work.terms.some(term => term.includes(query))) partial.push(work);
      }
    });
    matches = exact.concat(partial);
    shown = 0;
    const count = unavailable.length === scope.length ? "" : number(matches.length)+" matching records. ";
    $("#status").textContent = count + (unavailable.length ? "Index unavailable for "+unavailable.join(", ")+". Try again." : "");
    more();
  },180);
}
async function start() {
  const doc = await json("../manifest.json");
  if (doc.repository !== "redwolf966/Watcher-Data") throw new Error("Unexpected catalog");
  if (doc.schemaVersion !== 1) throw new Error("Unsupported schema");
  platforms = doc.platforms;
  keys = Object.keys(names).filter(id=>platforms[id]).sort((a,b)=>platforms[b].titles-platforms[a].titles);
  if (!keys.length) throw new Error("No data");
  catalogs();
  downloads();
  overview(doc);
  $("#filesFor").onchange = downloads;
  $("#term").oninput = search;
  $("#provider").onchange = search;
  $("#reset").onclick = () => {
    $("#provider").value = $("#term").value = "";
    search();
    $("#term").focus();
  };
  $("#more").onclick = more;
  $("#data").hidden = false;
  if (location.hash === "#search") $("#term").focus();
  else if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
}
start().catch(() => {
  $("#date").textContent = "Snapshot unavailable. Serve the repository root over HTTP and check the manifest.";
});
