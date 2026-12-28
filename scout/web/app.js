"use strict";
const $ = (s) => document.querySelector(s),
  esc = (s) =>
    String(s ?? "").replace(
      /[&<>"']/g,
      (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
    );
let active = sessionStorage.scoutProfile || "";
const key = location.hash.slice(1) || sessionStorage.scout;
if (key) sessionStorage.scout = key;
history.replaceState(null, "", "/");
const stages = ["New", "Saved", "Applied", "Interview", "Offer", "Closed"];
const pages = ["Overview", "Jobs", "Insights", "Settings"];
const paths = [
  "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  "M3 7h18v13H3z M8 7V4h8v3 M3 12h18 M11 12v2h2v-2",
  "M3 21h18 M6 17v-5 M12 17V4 M18 17V8",
  "M3 7h5m4 0h9 M8 4h4v6H8z M3 17h11m4 0h3 M14 14h4v6h-4z",
  "M9 5l7 7-7 7",
  "M5 12h14M12 5v14",
  "M5 3h14v18l-7-5-7 5z",
  "M2 5h20v14H2z M2 5l10 8L22 5",
  "M3 5h18v16H3z M3 10h18 M8 3v4 M16 3v4",
];
const icon = (n) =>
  `<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="${paths[n]}"/></svg>`;
const scene = `<svg viewBox="0 0 520 240" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">
<defs><linearGradient id="sky"><stop stop-color="#123b42"/><stop offset="1" stop-color="#286869"/></linearGradient></defs>
<rect width="520" height="240" fill="url(#sky)"/>
<g stroke="#9be4ce" opacity=".19" fill="none">${[94, 121, 148, 175].map((r) => `<circle cx="360" cy="130" r="${r}"/>`).join("")}</g>
<circle cx="360" cy="130" r="69" fill="#ffd28d"/>
<path fill="#ec976e" d="M238 176L307 119L338 136L398 95L473 163L520 150V240H238Z"/>
<path fill="#4ca69b" d="M0 235Q115 215 220 130L282 159L335 142L442 191L520 93V240H0Z"/>
<path fill="#297c75" d="M0 240L176 176Q300 223 520 122V240Z"/>
<path fill="#0c5356" d="M0 240Q188 153 346 207L520 165V240Z"/>
<path fill="#ffdea8" d="M198 240Q235 213 355 190T356 167Q506 178 365 199T282 240Z"/>
<path fill="#123b42" d="M0 240H203Q163 214 0 193Z M340 240Q425 213 520 196V240Z"/>
<path stroke="#d6f7e7" stroke-width="2" fill="none" d="M173 67q9-3 16 5q2-8 13-10M218 44q8 0 11 5q5-8 12-7"/></svg>`;
let state,
  demo = false,
  page = 0,
  sample = [],
  skills = [],
  timer,
  modalAction;
const fresh = () => ({
  query: "",
  stage: "",
  remote: false,
  pay: "",
  currency: "USD",
  source: "",
  limit: 50,
});
let filter = fresh();
const rows = () => (demo ? sample : state.jobs);
const opts = (list, current) =>
  list.map((v) => `<option ${v === current ? "selected" : ""}>${esc(v)}</option>`).join("");
const currencies = ["USD", "EUR", "GBP", "INR", "CAD", "AUD"];
function notify(msg) {
  $("#toast").textContent = msg;
  clearTimeout(timer);
  timer = setTimeout(() => ($("#toast").textContent = ""), 4500);
}
async function api(route, body = {}) {
  const res = await fetch("/" + route, {
    method: "POST",
    headers: { "X-Scout": key || "", "X-Scout-Profile": active, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (route === "export" && res.ok) return res.blob();
  const data = await res.json();
  if (!res.ok) throw Error(data.error || "Please retry.");
  return data;
}
function samples() {
  return [
    "Product Designer|Studio Fern|Toronto|Interview|115000",
    "Data Analyst|Maple Works|Remote|New|87000",
    "Design Engineer|Orbit Labs|Austin|Saved|130000",
    "UX Researcher|Paper Kite|New York|Applied|110000",
    "Product Designer|Arc Studio|London|Offer|92000",
    "Data Engineer|Elm Systems|Remote|Saved|129000",
    "UI Designer|Solstice|Boston|Applied|72000",
    "Product Analyst|Wild Pine|Seattle|New|81000",
    "Design Lead|Dawn House|Remote|Interview|135000",
    "Research Analyst|East Bay|Austin|Applied|90000",
    "UX Writer|North Sky|Boston|Saved|0",
    "UI Engineer|Birch|Toronto|New|103000",
  ].map((v, i) => {
    const [title, company, location, stage, pay] = v.split("|");
    return {
      id: "demo" + i,
      title,
      company,
      location,
      stage,
      pay: +pay,
      source: "Sample",
      currency: i === 4 ? "GBP" : "USD",
      remote: location === "Remote",
      notes: "",
      seen: new Date(Date.now() - i * 86400000).toISOString(),
      applied: ["Interview", "Applied", "Offer"].includes(stage) ? "2026-01-01" : "",
      description:
        i % 2
          ? "SQL, Python, reporting and data analysis."
          : "User research, Figma, prototyping and product design.",
    };
  });
}
function score(j) {
  const text = [j.title, j.description].join(" ").toLowerCase();
  return skills.filter((x) => text.includes(x)).length;
}
function jobList(items) {
  return (
    items
      .map(
        (
          j,
        ) => `<button class="job" data-job="${esc(j.id)}"><span class="tile">${esc(j.company.slice(0, 2).toUpperCase())}</span>
 <span><strong>${esc(j.title)}</strong><em>${esc(j.company)} · ${esc(j.source)}${skills.length ? " · " + score(j) + "/" + skills.length + " terms" : ""}</em></span>
 <span class="place">${esc(j.location || "Location unspecified")}${j.remote && !/remote/i.test(j.location) ? " · Remote" : ""}<em>${j.pay ? esc(j.currency) + " " + j.pay.toLocaleString() + " / yr" : "Pay unknown"}</em></span>
 <span class="badge ${j.stage}">${j.stage}</span>${icon(4)}</button>`,
      )
      .join("") ||
    '<div class="empty"><h3>No jobs here yet</h3><p>Try a broader search, clear filters or add a job yourself.</p></div>'
  );
}
function list() {
  const f = filter;
  let result = rows().filter(
    (j) =>
      (!f.stage || j.stage === f.stage) &&
      (!f.source || j.source === f.source) &&
      (!f.remote || j.remote) &&
      (!+f.pay || (j.currency === f.currency && j.pay >= +f.pay)) &&
      [j.title, j.company, j.location].join(" ").toLowerCase().includes(f.query.toLowerCase()),
  );
  result.sort((a, b) => score(b) - score(a) || b.seen.localeCompare(a.seen));
  $("#count").textContent = result.length + " jobs";
  $("#results").innerHTML =
    jobList(result.slice(0, f.limit)) +
    (result.length > f.limit ? "<button data-more>Show more</button>" : "");
}
function bars(counts) {
  const max = Math.max(1, ...Object.values(counts));
  return (
    Object.entries(counts)
      .map(
        ([k, v]) =>
          `<div class="row">${esc(k)}<b>${v}</b></div><div class="bar"><div style="width:${(v * 100) / max}%"></div></div>`,
      )
      .join("") || "<p>Search or add a job to see a breakdown.</p>"
  );
}
function render() {
  const jobs = rows(),
    count = (s) => jobs.filter((j) => j.stage === s).length;
  $("#nav").innerHTML = pages
    .map((v, i) => `<button data-page="${i}" class="${i === page ? "on" : ""}">${icon(i)}${v}</button>`)
    .join("");
  $("#workspaces").hidden = demo || !state.profiles;
  if (!demo && state.profiles) {
    $("#spaces").innerHTML = Object.entries(state.profiles)
      .map(
        ([id, name]) =>
          `<option value="${esc(id)}" ${id === state.profile_id ? "selected" : ""}>${esc(name)}</option>`,
      )
      .join("");
    $("#spaces").disabled = state.busy;
    $("#importProfile").disabled = state.busy;
  }
  $("#demo").textContent = demo ? "Exit demo" : "Try demo";
  $("#version").textContent = "MC Scout  /  v" + state.version;
  $("#quit").hidden = state.container;
  $("#eyebrow").textContent = demo
    ? "Fictional workspace"
    : new Date().toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" });
  $("#title").textContent = ["Your overview", "Job library", "Application insights", "Settings"][page];
  $("#search").disabled = state.busy && !demo;
  $("#search").textContent =
    state.busy && !demo ? "Searching…" : state.plan && !demo ? "Run profile" : "New search";
  $("#notice").innerHTML = demo
    ? '<div class="banner row">Sample data · edits disappear when you leave.<button data-exit>Exit demo</button></div>'
    : state.last
      ? `<div class="banner info row"><span>${esc(state.progress || state.report)} · ${esc(state.last.replace("T", " ").slice(0, 16))}</span>${state.busy ? "<button data-stop>Stop search</button>" : "<button data-settings>Search settings</button>"}</div>`
      : "";
  const stats = `<div class="cards">${[
    ["All jobs", "", 1],
    ["Saved", "Saved", 6],
    ["Applied", "Applied", 7],
    ["Interview", "Interview", 8],
  ]
    .map(
      ([label, s, n]) =>
        `<button class="stat" data-stage="${s}"><span>${label}</span><b class="number">${s ? count(s) : jobs.length}</b>${icon(n)}</button>`,
    )
    .join("")}</div>`;
  const actions = `<button data-export>Export all to Excel</button>`;
  let content = "";
  if (page === 0) {
    const first = !jobs.length;
    content =
      `<div class="hero">${scene}<h2>${first ? "Find your <i>next role.</i>" : "Your <i>shortlist.</i>"}</h2>
 <p>${first ? "Choose a role and a location. Track applications and keep notes in one private workspace." : count("New") + " new jobs to review. " + count("Interview") + " at the interview stage."}</p>
 <button data-hero>${first ? (state.plan ? "Run profile" : "Set up a search") : "Review new jobs"} &nbsp; →</button></div>` +
      stats +
      `<div class="panel"><div class="row"><h2>Recently added</h2><button class="link" data-page="1">All jobs →</button></div>
 ${first ? '<div class="empty"><h3>Want to look around first?</h3><p>Explore a fictional job search before creating your own.</p><button data-exit>Open sample workspace</button></div>' : '<div class="jobs">' + jobList([...jobs].sort((a, b) => b.seen.localeCompare(a.seen)).slice(0, 6)) + "</div>"}</div>`;
  }
  if (page === 1) {
    content = `<div class="panel"><div class="row"><h2 id="count"></h2><div class="actions"><button data-match>${skills.length ? "Match · " + skills.length + " terms" : "Match résumé"}</button>${actions}</div></div>
 <div class="tools"><input aria-label="Filter jobs" data-filter="query" placeholder="Role, company or city" value="${esc(filter.query)}">
 <select aria-label="Stage" data-filter="stage"><option value="">All stages</option>${opts(stages, filter.stage)}</select>
 <select aria-label="Source" data-filter="source"><option value="">All sources</option>${opts([...new Set(jobs.map((j) => j.source))], filter.source)}</select>
 <label><input type="checkbox" data-filter="remote" ${filter.remote ? "checked" : ""}> Remote</label></div>
 <div class="tools"><input type="number" min="0" aria-label="Minimum annual pay" data-filter="pay" placeholder="Minimum annual pay" value="${esc(filter.pay)}">
 <select aria-label="Pay currency" data-filter="currency">${opts(currencies, filter.currency)}</select><button class="link" data-clear>Reset filters</button></div>
 <p class="muted">Pay is estimated. A bare $ is treated as USD. A minimum excludes unknown salaries and other currencies. Verify remote eligibility on the listing.</p><div id="results"></div></div>`;
  }
  if (page === 2) {
    const applied = jobs.filter((j) => j.applied).length;
    content =
      stats +
      `<div class="split"><div class="panel"><h2>Current stages</h2>${bars(Object.fromEntries(stages.map((s) => [s, count(s)])))}</div>
 <div class="panel"><h2>Where jobs came from</h2>${bars(Object.fromEntries([...new Set(jobs.map((j) => j.source))].map((s) => [s, jobs.filter((j) => j.source === s).length])))}
 <h3>${applied} applications recorded · ${count("Offer")} current offers</h3><p>Applied, Interview and Offer mark the date you applied. Changing stages keeps that date.</p>${actions}</div></div>`;
  }
  if (page === 3) {
    content = `<div class="panel"><h2>Search & refresh</h2><h3>${esc(state.roles || "No saved search")}</h3><p>${esc(state.places || "Any location")} · ${esc(state.sources.join(", "))}</p>
 <p>${state.hours ? "Every " + state.hours + " hours while Scout runs." : "Automatic refresh is off."} A new search replaces your schedule and keeps previous jobs.</p>
 <div class="actions"><button data-search>Edit search</button>${state.hours ? "<button data-pause>Pause refresh</button>" : ""}</div></div>
 <div class="panel"><h2>Telegram</h2><p>${state.alerts ? "Connected. Only new listings are sent. If delivery fails, check bot permissions and reconnect." : "Send a workbook with new listings to a private chat."}</p>
 <button data-alert>${state.alerts ? "Disconnect" : "Connect Telegram"}</button></div>
 <div class="panel"><h2>Local workspace</h2><p>Saved on this computer, separate from legacy Excel files. Closing the tab keeps Scout running. Use Quit Scout to stop refreshes on desktop.</p>${actions}</div>`;
  }
  if (!demo && state.plan && (page === 0 || page === 3)) content = previewPlan(state.plan) + content;
  $("#content").innerHTML = content;
  if (page === 1) list();
}

function modal(title, fields, action, label, extra = "") {
  $("#dialogTitle").textContent = title;
  $("#fields").innerHTML = fields;
  $("#error").textContent = "";
  $("#buttons").innerHTML = `<button class="primary" type="submit">${label}</button>` + extra;
  modalAction = action;
  $("#modal").showModal();
}
const field = (name, label, value = "", attrs = "") =>
  `<label>${label}<input name="${name}" value="${esc(value)}" ${attrs}></label>`;
const check = (name, label, on) =>
  `<label><input type="checkbox" name="${name}" ${on ? "checked" : ""}> ${label}</label>`;
function leave() {
  demo = !demo;
  sample = demo ? samples() : [];
  page = 0;
  filter = fresh();
  skills = [];
  render();
}
function previewPlan(plan) {
  const n = plan.deep_locations.length,
    m = plan.wide_locations.length;
  const count = n * plan.keywords.length + m * plan.keywords_lite.length;
  const unique = new Set([...plan.deep_locations, ...plan.wide_locations]).size;
  return `<div class="banner info"><h3>${esc(plan.name)}</h3>
  <strong>${plan.keywords.length} keywords · ${unique} locations · ${count} searches</strong>
  ${[
    [n, plan.keywords, plan.deep_locations, "Main"],
    [m, plan.keywords_lite, plan.wide_locations, "Wide"],
  ]
    .map(([size, keys, places, label]) =>
      size
        ? `<details><summary>${label} · ${keys.length} keywords × ${size} locations</summary><p>${esc(keys.join(" · "))}</p><p>${esc(places.join(" · "))}</p></details>`
        : "",
    )
    .join("")}</div>`;
}

function showSpace(data) {
  state = data;
  active = data.profile_id;
  sessionStorage.scoutProfile = active;
  page = 0;
  filter = fresh();
  skills = [];
  render();
}

function importProfile() {
  let draft;
  modal(
    "Import a search",
    `<p>Choose a Classic <b>profile.local.json</b> or <b>profile.json</b>. Scout copies only keywords and locations. The original file stays unchanged.</p>
  <label>Search profile<input type="file" accept=".json,application/json" id="profileFile" required></label>
  <label>Workspace name<input name="name" required placeholder="Choose a file first"></label>
  <div id="preview" aria-live="polite"></div>
  <p class="muted">Your new workspace starts empty. No history, alerts, schedules, paths, advanced matching rules or page settings are imported. You choose the sources before the first search.</p>`,
    async (d) => {
      if (!draft) throw Error("Choose a valid Classic profile.");
      const data = await api("import", { name: d.name, search: draft });
      showSpace(data);
      notify("Profile ready. Select Run profile to choose sources.");
    },
    "Create workspace",
  );
  const name = $("#form").elements.name;
  const file = $("#profileFile");
  file.onchange = async () => {
    draft = null;
    name.value = "";
    $("#preview").textContent = "";
    $("#error").textContent = "";
    const selected = file.files[0];
    if (!selected) return;
    try {
      if (selected.size > 1048576) throw Error("Choose a search profile under 1 MB.");
      const raw = JSON.parse(await selected.text());
      if (file.files[0] !== selected) return;
      const s = raw?.search;
      if (!s || !Array.isArray(s.keywords))
        throw Error("Choose a Classic search profile with keywords.");
      const clean = (list) => {
        if (!Array.isArray(list) || list.some((v) => typeof v !== "string" || !v.trim()))
          throw Error("Each search list must contain text.");
        return [...new Set(list.map((v) => v.trim()))];
      };
      const candidate = {
        keywords: clean(s.keywords),
        keywords_lite: clean(s.keywords_lite ?? s.keywords.slice(0, 3)),
        deep_locations: clean(s.deep_locations ?? []),
        wide_locations: clean(s.wide_locations ?? []),
      };
      if (
        !candidate.keywords.length ||
        !(candidate.deep_locations.length + candidate.wide_locations.length) ||
        (candidate.wide_locations.length && !candidate.keywords_lite.length)
      )
        throw Error("Check the profile’s keywords and locations.");
      name.value = typeof raw.name === "string" ? raw.name : selected.name.replace(/\.json$/i, "");
      $("#preview").innerHTML = previewPlan({ ...candidate, name: "Search preview" });
      draft = candidate;
    } catch (error) {
      $("#error").textContent =
        error instanceof SyntaxError
          ? "This file is not valid JSON. Choose a Classic profile."
          : error.message;
    }
  };
}
function search() {
  if (demo) {
    if (!confirm("Leave the demo and start a real search?")) return;
    leave();
  }
  modal(
    state.plan ? "Run profile" : "New search",
    `${
      state.plan
        ? previewPlan(state.plan)
        : `<p>Separate alternatives with commas. Leave locations blank to search broadly.</p>
 ${field("roles", "Job titles or keywords", state.roles, 'required placeholder="Data analyst, SQL"')}
 ${field("places", "Locations", state.places, 'placeholder="Toronto, Remote"')}`
    }
 <h3 style="margin-top:18px">Job sources</h3>
 ${["Jobicy", "Arbeitnow", "LinkedIn"].map((s) => check(s, s, state.sources.includes(s))).join("")}
 <p class="muted">Jobicy and Arbeitnow filter recent public listings locally. Try one keyword first. LinkedIn sends your search terms to its public listing page and may limit access. Select it only where permitted. Each combination checks one page, about one second or more per search. You can stop a running search.</p>
 <label>Refresh while Scout is running<select name="hours">${[0, 6, 12, 24].map((h) => `<option value="${h}" ${state.hours === h ? "selected" : ""}>${h ? "Every " + h + " hours" : "Manual only"}</option>`).join("")}</select></label>
 <p class="muted">Previous jobs stay in your library. ${state.alerts ? "New listings will also go to Telegram." : ""}</p>`,
    async (d) => {
      state = await api("search", {
        roles: d.roles,
        places: d.places,
        sources: ["Jobicy", "Arbeitnow", "LinkedIn"].filter((s) => d[s]),
        hours: +d.hours,
      });
      page = 0;
      filter = fresh();
    },
    "Search now",
  );
}
function edit(j = {}) {
  const link =
    j.url && /^https:\/\//i.test(j.url)
      ? `<a class="btn" target="_blank" rel="noopener noreferrer" href="${esc(j.url)}">View listing ↗</a>`
      : "";
  modal(
    j.id ? "Job details" : "Add a job",
    `<div class="grid">${field("title", "Role", j.title, "required") + field("company", "Company", j.company, "required")}
 ${field("location", "Location", j.location)}<label>Stage<select name="stage">${opts(stages, j.stage || "Saved")}</select></label>
 ${field("pay", "Annual pay", j.pay || "", 'type="number" min="0" max="1000000000"')}<label>Currency<select name="currency">${opts([...new Set([...currencies, j.currency || "USD"])], j.currency || "USD")}</select></label></div>
 ${check("remote", "Remote", j.remote)}
 ${!j.id ? field("url", "Listing URL (optional)", "", 'type="url" placeholder="https://"') : "<p>" + esc(j.source) + " · First seen " + esc(j.seen.slice(0, 10)) + "</p>"}
 ${j.description ? '<details><summary>Read listing details</summary><p class="description">' + esc(j.description) + "</p></details>" : ""}
 <label>Private notes<textarea name="notes" maxlength="5000">${esc(j.notes)}</textarea></label>`,
    async (d) => {
      d.id = j.id;
      d.remote = !!d.remote;
      if (demo) {
        Object.assign(j, d, { pay: +d.pay, seen: j.seen || new Date().toISOString(), source: "Sample" });
        if (!j.id) {
          j.id = "sample" + Date.now();
          sample.unshift(j);
        }
        if (["Applied", "Offer", "Interview"].includes(j.stage)) j.applied = true;
      } else state = await api("edit", d);
      notify(demo ? "Demo updated" : "Job saved");
    },
    "Save job",
    link + (j.id ? '<button type="button" class="danger" id="remove">Remove</button>' : ""),
  );
  if (j.id)
    $("#remove").onclick = async () => {
      if (!confirm("Remove this job and its notes?")) return;
      if (demo) sample = sample.filter((x) => x !== j);
      else state = await api("delete", { id: j.id });
      $("#modal").close();
      render();
    };
}
function match() {
  modal(
    "Match résumé",
    `<p>Paste your skills or résumé text. Scout ranks listings by how many distinct terms appear in the title and available description.</p>
 <label>Text to compare<textarea name="text" maxlength="50000" placeholder="SQL, Python, Tableau, Excel">${esc(skills.join(", "))}</textarea></label>
 <p class="muted">This is keyword overlap, not a hiring prediction. Text stays in this tab. Blank the field and apply to clear matching.</p>`,
    (d) => {
      skills = [
        ...new Set(
          (d.text.toLowerCase().match(/[\p{L}\d][\p{L}\d+#.-]*/gu) || []).filter(
            (x) =>
              x.length > 1 &&
              !/^(the|and|to|in|as|or|of|for|my|with|at|is|from|on|an|by|it|was|have|that|are|this|your|you|our|we)$/.test(
                x,
              ),
          ),
        ),
      ].slice(0, 250);
    },
    "Apply ranking",
  );
}
async function telegram() {
  if (state.alerts) {
    if (confirm("Stop alerts and forget the saved bot token?")) {
      state = await api("disconnect");
      render();
    }
    return;
  }
  modal(
    "Connect Telegram",
    `<p>1. Open <a href="https://t.me/BotFather" target="_blank" rel="noreferrer">@BotFather</a> and send /newbot. Keep its token private.</p>
 <p>2. Open your new bot and send /start.</p>${field("token", "Bot token", "", 'type="password" autocomplete="off" required')}
 <button type="button" id="find">Find chats</button>
 <label>3. Confirm the destination<select name="chat" id="chats"><option value="">Choose a recent chat</option></select></label>
 <details><summary>Can't find your chat?</summary>
 <p>Send /start to your bot, then try again. For groups, allow the bot to attach files. You can also paste a known numeric ID, including the minus sign.</p>
 ${field("manual", "Chat ID (optional)", "", "placeholder='-123456789'")}</details>
 <p>No message is sent during setup. After confirmation, new listings go to the chosen chat. Scout saves the token separately in plain text on this computer.</p>`,
    async (d) => {
      if (d.manual.trim() && d.chat) throw Error("Use a recent chat or a manual ID, not both.");
      const target = { token: d.token, chat: d.manual.trim() || d.chat };
      const verified = await api("telegram", { ...target, preview: true });
      if (
        !confirm(
          "Enable future workbook deliveries to " +
            verified.destination +
            " (" +
            verified.type +
            ", " +
            verified.id +
            ")?",
        )
      ) {
        throw Error("No change made. Check the selected destination.");
      }
      await api("telegram", { ...target, chat: verified.id });
      state = await api("state");
      notify("Telegram connected");
    },
    "Verify & enable",
  );
  $("#form").elements.token.oninput = () => {
    $("#chats").innerHTML = '<option value="">Choose a recent chat</option>';
  };
  $("#find").onclick = async () => {
    try {
      const { chats } = await api("telegram", {
        token: $("#form").elements.token.value,
        discover: true,
      });
      $("#chats").innerHTML =
        '<option value="">Choose a chat</option>' +
        Object.entries(chats)
          .map(([k, v]) => `<option value="${esc(k)}">${esc(v)} · ${esc(k)}</option>`)
          .join("");
      $("#error").textContent = "";
    } catch (e) {
      $("#error").textContent = e.message;
    }
  };
}
$("#form").onsubmit = async (e) => {
  e.preventDefault();
  const button = $("#buttons button");
  button.disabled = true;
  try {
    await modalAction(Object.fromEntries(new FormData(e.target)));
    $("#modal").close();
    render();
  } catch (err) {
    $("#error").textContent = err.message;
  } finally {
    button.disabled = false;
  }
};
$("#close").onclick = () => $("#modal").close();
$("#modal").onclose = () => {
  $("#fields").replaceChildren();
  modalAction = null;
};
$("#content").oninput = (e) => {
  let k = e.target.dataset.filter;
  if (k) {
    filter[k] = k === "remote" ? e.target.checked : e.target.value;
    filter.limit = 50;
    list();
  }
};
$("#spaces").onchange = async (e) => {
  const old = active;
  active = e.target.value;
  try {
    showSpace(await api("state"));
  } catch (err) {
    active = old;
    render();
    notify(err.message);
  }
};
document.onclick = async (e) => {
  const b = e.target.closest("button");
  if (!b || b.closest("dialog") || !state) return;
  const d = b.dataset;
  try {
    if (b.id === "demo" || "exit" in d) return leave();
    if (b.id === "importProfile") return importProfile();
    if ("stop" in d) {
      await api("stop");
      notify("Stopping after the current request…");
      return;
    }
    if (b.id === "add") return edit();
    if (b.id === "search" || "search" in d || ("hero" in d && !rows().length)) return search();
    if ("page" in d || "settings" in d) {
      page = "settings" in d ? 3 : +d.page;
      if (page === 3 && demo) {
        notify("Exit demo to use real settings.");
        page = 0;
      }
      window.scrollTo(0, 0);
    } else if ("stage" in d || "hero" in d) {
      page = 1;
      filter = { ...fresh(), stage: d.stage ?? "New" };
    } else if ("job" in d) return edit(rows().find((j) => j.id === d.job));
    else if ("clear" in d) {
      filter = fresh();
      skills = [];
    } else if ("match" in d) return match();
    else if ("more" in d) {
      filter.limit += 50;
      return list();
    } else if ("alert" in d) return await telegram();
    else if ("pause" in d) state = await api("pause");
    else if ("export" in d) {
      if (demo) return notify("Leave the demo to export your own jobs.");
      const a = document.createElement("a");
      a.href = URL.createObjectURL(await api("export"));
      a.download = "MC_Scout.xlsx";
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
      return;
    } else if (b.id === "quit") {
      if (confirm("Stop MC Scout and scheduled searches until next launch?")) {
        await api("quit");
        document.body.innerHTML = "<main><h2>Scout is closed.</h2><p>You can close this tab.</p></main>";
        clearInterval(poll);
      }
      return;
    } else return;
    render();
  } catch (err) {
    notify(err.message);
  }
};
async function refresh() {
  try {
    const requestSpace = active;
    const data = await api("state");
    if (requestSpace !== active) return;
    if (
      !state ||
      data.progress !== state.progress ||
      data.busy !== state.busy ||
      data.report !== state.report ||
      data.last !== state.last
    ) {
      state = data;
      if (!demo) render();
    }
  } catch (e) {
    if (!state && active && e.message === "Profile not found.") {
      active = "";
      sessionStorage.removeItem("scoutProfile");
      return refresh();
    }
    if (!state) {
      $("#workspaces").hidden = true;
      $("header").hidden = true;
      $("aside").hidden = true;
      $("#content").innerHTML =
        '<div class="panel"><h2>Reopen your workspace</h2><p>This link is missing its key or the app has restarted. On Windows, open MC Scout from Start. For Docker, use the current link from the command below.</p><code>docker compose exec scout python -m scout.launch_url</code></div>';
      clearInterval(poll);
    } else notify("Reopen MC Scout from the launcher to reconnect.");
  }
}
refresh();
let lastPoll = 0;
const poll = setInterval(() => {
  if (!state || state.busy || (state.hours && Date.now() - lastPoll > 30000)) {
    lastPoll = Date.now();
    refresh();
  }
}, 3000);
