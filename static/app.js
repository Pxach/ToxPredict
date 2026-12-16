"use strict";

(() => {
  // ------------------------------------------------------------------ text
  const I18N = {
    fr: {
      loading: "Chargement…", logout: "Déconnexion",
      login_title: "Connexion", login_sub: "Accès réservé aux médecins autorisés.",
      username: "Identifiant", password: "Mot de passe", sign_in: "Se connecter",
      pw_title: "Choisir un mot de passe", pw_sub: "Remplacez le mot de passe temporaire avant de continuer.",
      pw_current: "Mot de passe actuel", pw_new: "Nouveau mot de passe", pw_confirm: "Confirmer",
      pw_rules: "Au moins 12 caractères. Une phrase de passe est idéale.", pw_save: "Enregistrer",
      form_title: "Nouveau patient", hello: "Connecté : {name}",
      symptoms: "Symptômes", symptoms_hint: "Dans l'ordre d'apparition. Le premier compte comme symptôme initial.",
      symptom_search: "Rechercher un symptôme…", frequent: "Fréquents", no_match: "Aucun symptôme trouvé",
      first_symptom: "symptôme initial", remove: "Retirer", move_up: "Monter",
      max_reached: "Maximum {n} symptômes.",
      patient: "Patient", age: "Âge", years: "ans", months: "mois", unknown: "Inconnu",
      sex: "Sexe", sex_unknown: "Inconnu", city: "Ville", city_ph: "ex. Fès, Agadir…", region: "Région",
      region_unknown: "Inconnue / non précisée", city_maps_to: "→ {region}",
      exposure: "Exposition", optional: "facultatif",
      exposure_hint: "Renseigner ces deux champs améliore nettement la précision.",
      route: "Voie d'exposition", route_unknown: "Inconnue", circumstance: "Circonstance",
      circ_unknown: "Inconnue",
      predict: "Analyser", predicting: "Analyse…",
      err_age: "Indiquez l'âge ou cochez « Inconnu ».", err_age_range: "Âge invalide.",
      err_sex: "Choisissez le sexe (ou « Inconnu »).",
      results_title: "Résultat",
      disclaimer_title: "Aide à la décision uniquement.",
      disclaimer: "Ne remplace pas l'examen clinique, l'anamnèse ni l'avis du Centre Anti-Poison.",
      category: "Catégorie probable", substances: "Substances candidates",
      tier_confident: "Réponse fiable", tier_shortlist: "Incertain", tier_low: "Confiance faible",
      cat_hint_confident: "À ce niveau de confiance, la catégorie proposée était correcte dans {pct} des cas lors des tests.",
      cat_hint_shortlist: "Incertain : lors des tests, la bonne catégorie figurait parmi ces 3 dans {pct} des cas. Consultez le Centre Anti-Poison.",
      cat_hint_low: "Confiance faible : lors des tests, la bonne catégorie figurait parmi ces 3 dans {pct} des cas. Consultez le Centre Anti-Poison.",
      sub_hint_confident: "À ce niveau de confiance, la substance proposée était correcte dans {pct} des cas lors des tests.",
      sub_hint_shortlist: "Incertain : lors des tests, la bonne substance figurait parmi ces 3 dans {pct} des cas. Consultez le Centre Anti-Poison.",
      sub_hint_low: "Confiance trop faible pour proposer une substance. Consultez le Centre Anti-Poison.",
      show_others: "Voir les autres hypothèses", show_anyway: "Afficher quand même les hypothèses (peu fiables)",
      show_less: "Voir moins",
      note_optional_missing: "Voie et circonstance non renseignées : précision plus faible (catégorie correcte dans {a} des cas au lieu de {b}).",
      note_no_symptoms: "Aucun symptôme saisi : la prédiction repose uniquement sur le profil du patient.",
      note_age_missing: "Âge inconnu.",
      why: "Pourquoi ?", why_hint: "Touchez une catégorie ou une substance pour voir ce qui l'explique.",
      against: "◀ contre", for: "pour ▶", sup: "pour", opp: "contre",
      explaining: "{name} — {pct}",
      explain_text: "Oriente le plus vers ce résultat : {pos}.",
      explain_text_neg: " Va contre : {neg}.",
      explain_none: "Aucun facteur ne se détache nettement.",
      about_model: "À propos du modèle",
      m_version: "Version", m_trained: "Entraîné sur", m_cases: "Cas", m_cat_acc: "Catégorie : exacte / top 3",
      m_sub_acc: "Substance : exacte / top 5", m_note: "Mesuré sur 20 % des cas mis de côté, voie et circonstance renseignées.",
      m_cat_conf: "Catégorie : réponses fiables", m_sub_conf: "Substance : réponses fiables",
      m_conf_val: "{share} des cas, exactes à {acc}",
      m_cases_n: "{n} cas",
      edit: "Modifier", new_patient: "Nouveau patient",
      footer: "Données : Centre Anti-Poison et de Pharmacovigilance du Maroc, 1981–2014. Aucune donnée patient n'est enregistrée.",
      e_invalid_credentials: "Identifiant ou mot de passe incorrect.",
      e_account_locked: "Compte temporairement verrouillé après plusieurs échecs. Réessayez plus tard.",
      e_too_many_requests: "Trop de tentatives. Patientez quelques minutes.",
      e_network: "Connexion impossible. Vérifiez le réseau.",
      e_model_unavailable: "Le modèle n'est pas disponible pour le moment.",
      e_invalid_input: "Certaines valeurs sont invalides.",
      e_wrong_current_password: "Mot de passe actuel incorrect.",
      e_weak_password: "Mot de passe trop faible : {problems}.",
      e_mismatch: "Les deux mots de passe ne correspondent pas.",
      e_short: "Au moins 12 caractères.",
      e_generic: "Une erreur est survenue. Réessayez.",
      session_expired: "Session expirée. Reconnectez-vous.",
      yrs: "{n} ans", mos: "{n} mois",
    },
    en: {
      loading: "Loading…", logout: "Sign out",
      login_title: "Sign in", login_sub: "For authorised physicians only.",
      username: "Username", password: "Password", sign_in: "Sign in",
      pw_title: "Choose a password", pw_sub: "Replace your temporary password before continuing.",
      pw_current: "Current password", pw_new: "New password", pw_confirm: "Confirm",
      pw_rules: "At least 12 characters. A passphrase works well.", pw_save: "Save",
      form_title: "New patient", hello: "Signed in: {name}",
      symptoms: "Symptoms", symptoms_hint: "In the order they appeared. The first one counts as the initial symptom.",
      symptom_search: "Search a symptom…", frequent: "Frequent", no_match: "No symptom found",
      first_symptom: "initial symptom", remove: "Remove", move_up: "Move up",
      max_reached: "Maximum {n} symptoms.",
      patient: "Patient", age: "Age", years: "years", months: "months", unknown: "Unknown",
      sex: "Sex", sex_unknown: "Unknown", city: "City", city_ph: "e.g. Fès, Agadir…", region: "Region",
      region_unknown: "Unknown / not given", city_maps_to: "→ {region}",
      exposure: "Exposure", optional: "optional",
      exposure_hint: "Filling in these two fields clearly improves accuracy.",
      route: "Route of exposure", route_unknown: "Unknown", circumstance: "Circumstance",
      circ_unknown: "Unknown",
      predict: "Analyse", predicting: "Analysing…",
      err_age: "Enter the age or tick “Unknown”.", err_age_range: "Invalid age.",
      err_sex: "Choose the sex (or “Unknown”).",
      results_title: "Result",
      disclaimer_title: "Decision support only.",
      disclaimer: "Does not replace clinical examination, history taking or advice from the Poison Control Centre.",
      category: "Probable category", substances: "Candidate substances",
      tier_confident: "Confident", tier_shortlist: "Uncertain", tier_low: "Low confidence",
      cat_hint_confident: "At this confidence level, the suggested category was correct in {pct} of test cases.",
      cat_hint_shortlist: "Uncertain: in testing, the correct category was among these 3 in {pct} of cases. Consult the Poison Control Centre.",
      cat_hint_low: "Low confidence: in testing, the correct category was among these 3 in {pct} of cases. Consult the Poison Control Centre.",
      sub_hint_confident: "At this confidence level, the suggested substance was correct in {pct} of test cases.",
      sub_hint_shortlist: "Uncertain: in testing, the correct substance was among these 3 in {pct} of cases. Consult the Poison Control Centre.",
      sub_hint_low: "Confidence too low to suggest a substance. Consult the Poison Control Centre.",
      show_others: "Show other possibilities", show_anyway: "Show the model's guesses anyway (unreliable)",
      show_less: "Show less",
      note_optional_missing: "Route and circumstance not given: lower accuracy (correct category in {a} of cases instead of {b}).",
      note_no_symptoms: "No symptoms entered: the prediction relies on the patient profile only.",
      note_age_missing: "Age unknown.",
      why: "Why?", why_hint: "Tap a category or substance to see what drives it.",
      against: "◀ against", for: "for ▶", sup: "for", opp: "against",
      explaining: "{name} — {pct}",
      explain_text: "Points most towards this result: {pos}.",
      explain_text_neg: " Points away: {neg}.",
      explain_none: "No single factor stands out.",
      about_model: "About the model",
      m_version: "Version", m_trained: "Trained on", m_cases: "Cases", m_cat_acc: "Category: exact / top 3",
      m_sub_acc: "Substance: exact / top 5", m_note: "Measured on 20% of cases held out, with route and circumstance given.",
      m_cat_conf: "Category: confident answers", m_sub_conf: "Substance: confident answers",
      m_conf_val: "{share} of cases, {acc} correct",
      m_cases_n: "{n} cases",
      edit: "Edit", new_patient: "New patient",
      footer: "Data: Moroccan Poison Control and Pharmacovigilance Centre, 1981–2014. No patient data is stored.",
      e_invalid_credentials: "Wrong username or password.",
      e_account_locked: "Account temporarily locked after several failed attempts. Try again later.",
      e_too_many_requests: "Too many attempts. Wait a few minutes.",
      e_network: "Cannot connect. Check the network.",
      e_model_unavailable: "The model is not available right now.",
      e_invalid_input: "Some values are invalid.",
      e_wrong_current_password: "Current password is wrong.",
      e_weak_password: "Password too weak: {problems}.",
      e_mismatch: "The two passwords do not match.",
      e_short: "At least 12 characters.",
      e_generic: "Something went wrong. Please try again.",
      session_expired: "Session expired. Please sign in again.",
      yrs: "{n} years", mos: "{n} months",
    },
  };

  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } },
  };

  let lang = store.get("tox_lang") === "en" ? "en" : "fr";
  let csrf = null;
  let user = null;
  let opts = null;
  let explainSeq = 0;

  const blank = () => ({
    symptoms: [], ageUnit: "years", sex: null, route: "", input: null, result: null,
    explainKey: null, expanded: { type: false, substance: false },
  });
  let S = blank();

  // ------------------------------------------------------------------ helpers
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  function t(key, vars) {
    let s = (I18N[lang][key] ?? I18N.fr[key] ?? key);
    if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll(`{${k}}`, v);
    return s;
  }
  const L = (o) => (o ? (lang === "en" ? o.label_en : o.label_fr) ?? o.label : "");

  function h(tag, attrs = {}, ...children) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v === null || v === undefined || v === false) continue;
      if (k === "class") e.className = v;
      else if (k === "text") e.textContent = v;
      else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? "" : v);
    }
    for (const c of children.flat()) if (c !== null && c !== undefined) e.append(c);
    return e;
  }

  const norm = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();

  function pct(p) {
    if (p < 0.01) return lang === "fr" ? "< 1 %" : "<1%";
    const n = Math.round(p * 100);
    return lang === "fr" ? `${n} %` : `${n}%`;
  }

  function showError(elm, msg) {
    elm.textContent = msg || "";
    elm.hidden = !msg;
  }

  class ApiError extends Error {
    constructor(status, code, payload) { super(code); this.status = status; this.code = code; this.payload = payload; }
  }

  async function api(path, { method = "GET", body, quiet401 = false } = {}) {
    const headers = { Accept: "application/json" };
    if (body !== undefined) headers["Content-Type"] = "application/json";
    if (method !== "GET" && csrf) headers["X-CSRF-Token"] = csrf;
    let res;
    try {
      res = await fetch(path, {
        method, headers, credentials: "same-origin", cache: "no-store",
        body: body === undefined ? undefined : JSON.stringify(body),
      });
    } catch {
      throw new ApiError(0, "network");
    }
    let data = null;
    try { data = await res.json(); } catch { /* empty body */ }
    if (!res.ok) {
      const code = data?.error?.code || "error";
      if (res.status === 401 && !quiet401) toLogin(t("session_expired"));
      else if (code === "password_change_required") show("password");
      throw new ApiError(res.status, code, data?.error);
    }
    return data;
  }

  function errMsg(e) {
    const key = `e_${e.code}`;
    return I18N[lang][key] ? t(key) : t("e_generic");
  }

  // ------------------------------------------------------------------ views
  const VIEWS = ["login", "password", "form", "results"];
  let current = null;

  function show(name) {
    $("#loading").hidden = true;
    for (const v of VIEWS) $(`#view-${v}`).hidden = v !== name;
    current = name;
    $("#logout").hidden = !user;
    window.scrollTo(0, 0);
    const heading = $(`#view-${name} h1`);
    if (heading) { heading.setAttribute("tabindex", "-1"); heading.focus({ preventScroll: true }); }
  }

  function toLogin(message) {
    csrf = null; user = null; opts = null;
    S = blank();                     // wipe any patient details from the page
    clearPatientForm();
    $("#login-form").reset();
    $("#password-form").reset();
    showError($("#login-error"), message || "");
    show("login");
  }

  // ------------------------------------------------------------------ language
  function applyLang() {
    document.documentElement.lang = lang;
    $("#lang-toggle").textContent = lang === "fr" ? "EN" : "FR";
    for (const e of $$("[data-i18n]")) e.textContent = t(e.dataset.i18n);
    for (const e of $$("[data-i18n-placeholder]")) e.placeholder = t(e.dataset.i18nPlaceholder);
    if (user) $("#hello").textContent = t("hello", { name: user.full_name || user.username });
    if (opts) buildFormWidgets();
    if (S.result) renderResults();
  }

  // ------------------------------------------------------------------ auth
  async function onAuthed(me) {
    csrf = me.csrf_token;
    user = me.user;
    user.must_change_password = me.must_change_password;
    $("#hello").textContent = t("hello", { name: user.full_name || user.username });
    if (me.must_change_password) { show("password"); return; }
    await loadOptions();
  }

  async function loadOptions() {
    try {
      opts = await api("/api/options");
    } catch (e) {
      if (e.status === 401 || e.code === "password_change_required") return;
      $("#loading").hidden = false;
      $("#loading").textContent = errMsg(e);
      return;
    }
    buildFormWidgets();
    show("form");
  }

  async function onLogin(ev) {
    ev.preventDefault();
    const f = ev.currentTarget;
    const btn = f.querySelector("button[type=submit]");
    showError($("#login-error"), "");
    const username = f.username.value.trim();
    const password = f.password.value;
    if (!username || !password) return;
    btn.disabled = true;
    try {
      const me = await api("/api/auth/login", { method: "POST", body: { username, password }, quiet401: true });
      f.password.value = "";
      await onAuthed(me);
    } catch (e) {
      showError($("#login-error"), errMsg(e));
    } finally {
      btn.disabled = false;
    }
  }

  async function onChangePassword(ev) {
    ev.preventDefault();
    const f = ev.currentTarget;
    const err = $("#password-error");
    showError(err, "");
    if (f.new_password.value.length < 12) return showError(err, t("e_short"));
    if (f.new_password.value !== f.confirm.value) return showError(err, t("e_mismatch"));
    const btn = f.querySelector("button[type=submit]");
    btn.disabled = true;
    try {
      await api("/api/auth/change-password", {
        method: "POST", body: { current_password: f.current_password.value, new_password: f.new_password.value },
      });
      f.reset();
      user.must_change_password = false;
      await loadOptions();
    } catch (e) {
      if (e.code === "weak_password") showError(err, t("e_weak_password", { problems: (e.payload?.problems || []).join(", ") }));
      else if (e.status !== 401) showError(err, errMsg(e));
    } finally {
      btn.disabled = false;
    }
  }

  async function onLogout() {
    try { await api("/api/auth/logout", { method: "POST", quiet401: true }); } catch { /* already signed out */ }
    toLogin("");
  }

  // ------------------------------------------------------------------ form widgets
  const symByCode = () => Object.fromEntries(opts.symptoms.map((s) => [s.code, s]));

  function buildFormWidgets() {
    // quick-pick symptoms: the 10 most frequent in the registry
    const quick = $("#sym-quick");
    quick.replaceChildren(...opts.symptoms.slice(0, 10).map((s) =>
      h("button", { type: "button", class: "chip", "data-code": s.code, onclick: () => toggleSymptom(s.code) }, L(s))));
    renderSymptoms();

    // sex
    const sexes = [...opts.sexes, { code: "", label_fr: t("sex_unknown"), label_en: t("sex_unknown") }];
    $("#sex").replaceChildren(...sexes.map((s) => h("button", {
      type: "button", role: "radio", "data-value": s.code, "aria-checked": String(S.sex === s.code),
      onclick: () => { S.sex = s.code; syncSeg("#sex", s.code); },
    }, L(s))));

    // route
    const routes = [...opts.routes, { code: "", label_fr: t("route_unknown"), label_en: t("route_unknown") }];
    $("#route").replaceChildren(...routes.map((r) => h("button", {
      type: "button", role: "radio", "data-value": r.code, "aria-checked": String(S.route === r.code),
      onclick: () => { S.route = r.code; syncSeg("#route", r.code); },
    }, L(r))));

    // circumstance
    const circ = $("#circumstance");
    const keepC = circ.value;
    circ.replaceChildren(h("option", { value: "" }, t("circ_unknown")),
      ...opts.circumstances.map((c) => h("option", { value: c.code }, L(c))));
    circ.value = keepC;

    // regions + city helper
    const reg = $("#region");
    const keepR = reg.value;
    reg.replaceChildren(h("option", { value: "" }, t("region_unknown")),
      ...opts.regions.map((r) => h("option", { value: r.code },
        r.cities.length ? `${r.label} (${r.cities.slice(0, 3).join(", ")})` : r.label)));
    reg.value = keepR;
    const cities = opts.regions.flatMap((r) => r.cities.map((c) => ({ city: c, region: r.code })))
      .sort((a, b) => a.city.localeCompare(b.city, "fr"));
    $("#city-list").replaceChildren(...cities.map((c) => h("option", { value: c.city })));
    syncSeg("#age-unit", S.ageUnit);
  }

  function syncSeg(sel, value) {
    for (const b of $$(`${sel} button`)) b.setAttribute("aria-checked", String(b.dataset.value === value));
  }

  function cityToRegion() {
    const q = norm($("#city").value);
    if (!q) return;
    const hit = opts.regions.find((r) => r.cities.some((c) => norm(c) === q));
    if (hit) $("#region").value = hit.code;
  }

  // ------------------------------------------------------------------ symptoms
  function toggleSymptom(code) {
    const i = S.symptoms.indexOf(code);
    if (i >= 0) S.symptoms.splice(i, 1);
    else if (S.symptoms.length < opts.max_symptoms) S.symptoms.push(code);
    renderSymptoms();
  }

  function renderSymptoms() {
    const by = symByCode();
    const max = opts.max_symptoms;
    $("#sym-count").textContent = `${S.symptoms.length}/${max}`;
    $("#sym-selected").replaceChildren(...S.symptoms.map((code, i) => h("li", {},
      h("span", { class: "num", "aria-hidden": "true" }, String(i + 1)),
      h("span", { class: "name" }, L(by[code]), i === 0 ? h("small", {}, t("first_symptom")) : null),
      i > 0 ? h("button", {
        type: "button", class: "icon-btn", "aria-label": `${t("move_up")}: ${L(by[code])}`, title: t("move_up"),
        onclick: () => { [S.symptoms[i - 1], S.symptoms[i]] = [S.symptoms[i], S.symptoms[i - 1]]; renderSymptoms(); },
      }, "↑") : null,
      h("button", {
        type: "button", class: "icon-btn", "aria-label": `${t("remove")}: ${L(by[code])}`, title: t("remove"),
        onclick: () => toggleSymptom(code),
      }, "✕"))));
    const full = S.symptoms.length >= max;
    for (const b of $$("#sym-quick .chip")) {
      const on = S.symptoms.includes(b.dataset.code);
      b.setAttribute("aria-pressed", String(on));
      b.disabled = full && !on;
    }
    const search = $("#sym-search");
    search.disabled = full;
    search.placeholder = full ? t("max_reached", { n: max }) : t("symptom_search");
  }

  let comboIndex = -1;
  function comboMatches() {
    const q = norm($("#sym-search").value);
    if (!q) return [];
    return opts.symptoms.filter((s) => !S.symptoms.includes(s.code) &&
      [s.label_fr, s.label_en, s.code].some((x) => norm(x).includes(q))).slice(0, 8);
  }

  function renderCombo() {
    const list = $("#sym-list");
    const input = $("#sym-search");
    const items = comboMatches();
    if (!input.value.trim()) { closeCombo(); return; }
    comboIndex = Math.min(comboIndex, items.length - 1);
    list.replaceChildren(...(items.length ? items.map((s, i) => h("li", {
      role: "option", id: `sym-opt-${i}`, "aria-selected": String(i === comboIndex), "data-code": s.code,
      onmousedown: (e) => e.preventDefault(),
      onclick: () => pickSymptom(s.code),
    }, h("span", {}, L(s)), h("small", {}, lang === "en" ? s.label_fr : s.label_en)))
      : [h("li", { class: "empty", "aria-disabled": "true" }, t("no_match"))]));
    list.hidden = false;
    input.setAttribute("aria-expanded", "true");
    if (comboIndex >= 0) input.setAttribute("aria-activedescendant", `sym-opt-${comboIndex}`);
    else input.removeAttribute("aria-activedescendant");
  }

  function closeCombo() {
    $("#sym-list").hidden = true;
    $("#sym-search").setAttribute("aria-expanded", "false");
    $("#sym-search").removeAttribute("aria-activedescendant");
    comboIndex = -1;
  }

  function pickSymptom(code) {
    if (!S.symptoms.includes(code) && S.symptoms.length < opts.max_symptoms) S.symptoms.push(code);
    $("#sym-search").value = "";
    closeCombo();
    renderSymptoms();
    if (!$("#sym-search").disabled) $("#sym-search").focus();
  }

  function onComboKey(e) {
    const items = comboMatches();
    if (e.key === "ArrowDown") { e.preventDefault(); comboIndex = Math.min(comboIndex + 1, items.length - 1); renderCombo(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); comboIndex = Math.max(comboIndex - 1, 0); renderCombo(); }
    else if (e.key === "Enter") {
      e.preventDefault();
      const pick = items[comboIndex >= 0 ? comboIndex : 0];
      if (pick) pickSymptom(pick.code);
    } else if (e.key === "Escape") closeCombo();
  }

  // ------------------------------------------------------------------ submit
  function collectInput() {
    const ageErr = $("#age-error");
    showError(ageErr, "");
    let age_years = null;
    if (!$("#age-unknown").checked) {
      const raw = $("#age").value.trim().replace(",", ".");
      if (raw === "") { showError(ageErr, t("err_age")); return null; }
      const v = Number(raw);
      const years = S.ageUnit === "months" ? v / 12 : v;
      if (!Number.isFinite(v) || v < 0 || years > 120) { showError(ageErr, t("err_age_range")); return null; }
      age_years = Math.round(years * 100) / 100;
    }
    if (S.sex === null) { showError($("#form-error"), t("err_sex")); return null; }
    return {
      symptoms: [...S.symptoms],
      age_years,
      sex: S.sex || null,
      region: $("#region").value || null,
      route: S.route || null,
      circumstance: $("#circumstance").value || null,
    };
  }

  async function onPredict(ev) {
    ev.preventDefault();
    showError($("#form-error"), "");
    const input = collectInput();
    if (!input) return;
    const btn = $("#predict-btn");
    btn.disabled = true;
    btn.textContent = t("predicting");
    try {
      S.result = await api("/api/predict", { method: "POST", body: input });
      S.input = input;
      S.expanded = { type: false, substance: false };
      S.explanation = null;
      $("#factor-list").replaceChildren();
      $("#explain-for").textContent = "";
      $("#explain-text").textContent = "";
      S.explainKey = { target: "type", code: S.result.categories[0].code };
      renderResults();
      show("results");
      loadExplanation();
    } catch (e) {
      if (e.status !== 401) showError($("#form-error"), errMsg(e));
    } finally {
      btn.disabled = false;
      btn.textContent = t("predict");
    }
  }

  // ------------------------------------------------------------------ results
  function labelOf(list, code) { return L(list.find((x) => x.code === code)); }

  function renderResults() {
    const r = S.result, inp = S.input, by = symByCode();
    const m = opts.model.metrics;

    // what was entered
    const chips = [];
    inp.symptoms.forEach((c, i) => chips.push(`${i + 1}. ${L(by[c])}`));
    if (inp.age_years !== null) {
      chips.push(inp.age_years >= 1 ? t("yrs", { n: inp.age_years }) : t("mos", { n: Math.round(inp.age_years * 12) }));
    }
    if (inp.sex) chips.push(labelOf(opts.sexes, inp.sex));
    if (inp.region) chips.push(opts.regions.find((x) => x.code === inp.region).label);
    if (inp.route) chips.push(labelOf(opts.routes, inp.route));
    if (inp.circumstance) chips.push(labelOf(opts.circumstances, inp.circumstance));
    chips.push(lang === "en" ? r.derived.season_en : r.derived.season_fr);
    $("#summary").replaceChildren(...chips.map((c) => h("span", { class: "chip" }, c)));

    // notes
    const notes = [];
    const known = m.type.fields_known, unknown = m.type.route_circumstance_unknown;
    if (r.notes.includes("no_symptoms")) notes.push(t("note_no_symptoms"));
    if (r.notes.includes("optional_missing")) {
      notes.push(t("note_optional_missing", { a: pct(unknown.accuracy), b: pct(known.accuracy) }));
    }
    if (r.notes.includes("age_missing")) notes.push(t("note_age_missing"));
    $("#notes").replaceChildren(...notes.map((n) => h("p", { class: "note" }, n)));

    // categories and substances, each with its own confidence tier
    const metricSet = r.notes.includes("optional_missing") ? "route_circumstance_unknown" : "fields_known";
    renderTarget("type", "cat", r.categories, (c) => [L(c), null], metricSet);
    renderTarget("substance", "sub", r.substances, (s) => [L(s), L(s.category)], metricSet);

    // model info
    const k = m.type.fields_known, sm = m.substance.fields_known;
    const cc = opts.model.confidence.type.test.fields_known.confident;
    const sc = opts.model.confidence.substance.test.fields_known.confident;
    $("#model-info").replaceChildren(h("dl", {},
      h("dt", {}, t("m_version")), h("dd", {}, opts.model.version),
      h("dt", {}, t("m_trained")), h("dd", {}, t("m_cases_n", { n: opts.model.n_cases.toLocaleString(lang) })),
      h("dt", {}, t("m_cat_acc")), h("dd", {}, `${pct(k.accuracy)} / ${pct(k.top3)}`),
      h("dt", {}, t("m_sub_acc")), h("dd", {}, `${pct(sm.accuracy)} / ${pct(sm.top5)}`),
      h("dt", {}, t("m_cat_conf")), h("dd", {}, t("m_conf_val", { share: pct(cc.share), acc: pct(cc.top1) })),
      h("dt", {}, t("m_sub_conf")), h("dd", {}, t("m_conf_val", { share: pct(sc.share), acc: pct(sc.top1) }))),
      h("p", { class: "hint", style: null }, t("m_note")));

    syncExplainSelection();
    // animate bars after layout
    requestAnimationFrame(() => {
      for (const b of $$("#view-results .bar > span")) b.style.width = b.dataset.w;
    });
    if (S.explanation) renderExplanation();
  }

  // Shows a ranked list according to its confidence tier (rule fitted at training time):
  //   confident -> the single answer; shortlist -> the top 3 + "uncertain";
  //   low -> categories: still the top 3 (in testing the right category is in it for ~83 % of low-confidence
  //          patients), with the warning; substances: no guess (top 3 right for only ~46 %).
  // The rest of the list stays one tap away; a list hidden by default is marked as unreliable when revealed.
  function renderTarget(target, prefix, items, names, metricSet) {
    const tier = S.result.confidence[target].tier;
    const conf = opts.model.confidence[target];
    const stats = conf.test[metricSet][tier];
    const k = conf.shortlist_k;
    const nDefault = { confident: 1, shortlist: k, low: target === "type" ? k : 0 }[tier];

    const badge = $(`#${prefix === "cat" ? "confidence" : "sub-confidence"}`);
    badge.className = `badge ${tier}`;
    badge.textContent = t(`tier_${tier}`);

    const hitRate = tier === "confident" ? stats.top1 : nDefault > 0 ? stats.top3 : null;
    $(`#${prefix}-hint`).textContent = t(`${prefix}_hint_${tier}`, hitRate === null ? undefined : { pct: pct(hitRate) });

    const open = S.expanded[target];
    const shown = open ? items : items.slice(0, nDefault);
    const list = $(`#${prefix}-list`);
    list.classList.toggle("unreliable", nDefault === 0 && open);
    list.replaceChildren(...shown.map((x) => {
      const [name, sub] = names(x);
      return resultItem(target, x.code, name, sub, x.probability);
    }));
    if (items.length > nDefault) {
      list.append(h("li", {}, h("button", {
        type: "button", class: "more-btn",
        onclick: () => { S.expanded[target] = !open; renderResults(); },
      }, open ? t("show_less") : nDefault === 0 ? t("show_anyway") : t("show_others"))));
    }
  }

  function resultItem(target, code, name, sub, p) {
    return h("li", {}, h("button", {
      type: "button", class: "result-btn", "data-target": target, "data-code": code, "aria-pressed": "false",
      onclick: () => { S.explainKey = { target, code }; syncExplainSelection(); loadExplanation(true); },
    },
      h("div", { class: "result-top" },
        h("span", { class: "result-name" }, name, sub ? h("small", {}, sub) : null),
        h("span", { class: "result-pct" }, pct(p))),
      h("div", { class: "bar", "aria-hidden": "true" }, h("span", { "data-w": `${Math.max(1, p * 100).toFixed(1)}%` }))));
  }

  function syncExplainSelection() {
    for (const b of $$(".result-btn")) {
      const on = S.explainKey && b.dataset.target === S.explainKey.target && b.dataset.code === S.explainKey.code;
      b.setAttribute("aria-pressed", String(!!on));
    }
  }

  async function loadExplanation(scroll = false) {
    const seq = ++explainSeq;
    const err = $("#explain-error");
    showError(err, "");
    $("#factor-list").classList.add("minor");
    try {
      const ex = await api("/api/explain", {
        method: "POST", body: { ...S.input, target: S.explainKey.target, class_code: S.explainKey.code },
      });
      if (seq !== explainSeq) return;          // a newer request superseded this one
      S.explanation = ex;
      renderExplanation();
      if (scroll) $("#explain-card").scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (e) {
      if (seq === explainSeq && e.status !== 401) showError(err, errMsg(e));
    } finally {
      if (seq === explainSeq) $("#factor-list").classList.remove("minor");
    }
  }

  function factorName(f) {
    const label = lang === "en" ? f.label_en : f.label_fr;
    const detail = lang === "en" ? f.detail_en : f.detail_fr;
    return { label, detail };
  }

  function renderExplanation() {
    const ex = S.explanation;
    if (!ex) return;
    $("#explain-for").textContent = t("explaining", { name: L(ex.class), pct: pct(ex.class.probability) });

    // keep factors that matter; the rest are noise for a reader
    const maxAbs = Math.max(...ex.factors.map((f) => Math.abs(f.contribution)), 1e-9);
    const shown = ex.factors.filter((f) => Math.abs(f.contribution) >= 0.03 * maxAbs || f.kind === "symptom").slice(0, 10);

    const describe = (f) => {
      const { label, detail } = factorName(f);
      return detail && f.kind !== "absent" ? `${label} (${detail})` : label;
    };
    const pos = shown.filter((f) => f.contribution > 0.05 * maxAbs).slice(0, 3).map(describe);
    const neg = shown.filter((f) => f.contribution < -0.05 * maxAbs).slice(0, 2).map(describe);
    $("#explain-text").textContent = pos.length
      ? t("explain_text", { pos: pos.join(", ") }) + (neg.length ? t("explain_text_neg", { neg: neg.join(", ") }) : "")
      : t("explain_none");

    $("#factor-list").replaceChildren(...shown.map((f) => {
      const { label, detail } = factorName(f);
      const w = `${(Math.abs(f.contribution) / maxAbs * 100).toFixed(1)}%`;
      const isPos = f.contribution >= 0;
      const negBar = h("span", { class: "neg-bar" });
      const posBar = h("span", { class: "pos-bar" });
      (isPos ? posBar : negBar).style.width = w;
      (isPos ? negBar : posBar).style.width = "0";
      return h("li", {},
        h("div", { class: "factor-label" },
          h("span", {}, label, detail ? h("small", {}, ` · ${detail}`) : null),
          h("span", { class: `dir ${isPos ? "pos" : "neg"}` }, isPos ? t("sup") : t("opp"))),
        h("div", { class: "diverge", "aria-hidden": "true" }, h("div", {}, negBar), h("div", {}, posBar)));
    }));
  }

  // ------------------------------------------------------------------ reset
  function clearPatientForm() {
    $("#patient-form").reset();
    $("#age").disabled = false;
    $("#sym-search").value = "";
    showError($("#form-error"), "");
    showError($("#age-error"), "");
    $("#summary").replaceChildren();
    $("#cat-list").replaceChildren();
    $("#sub-list").replaceChildren();
    $("#factor-list").replaceChildren();
    $("#explain-for").textContent = "";
    $("#explain-text").textContent = "";
    if (opts) { buildFormWidgets(); }
    closeCombo();
  }

  function newPatient() {
    S = blank();
    S.explanation = null;
    clearPatientForm();
    show("form");
  }

  // ------------------------------------------------------------------ wiring
  function bind() {
    $("#lang-toggle").addEventListener("click", () => {
      lang = lang === "fr" ? "en" : "fr";
      store.set("tox_lang", lang);
      applyLang();
    });
    $("#logout").addEventListener("click", onLogout);
    $("#login-form").addEventListener("submit", onLogin);
    $("#password-form").addEventListener("submit", onChangePassword);
    $("#patient-form").addEventListener("submit", onPredict);

    const search = $("#sym-search");
    search.addEventListener("input", () => { comboIndex = -1; renderCombo(); });
    search.addEventListener("keydown", onComboKey);
    search.addEventListener("blur", () => setTimeout(closeCombo, 120));

    $("#age-unit").addEventListener("click", (e) => {
      const b = e.target.closest("button");
      if (!b) return;
      S.ageUnit = b.dataset.value;
      syncSeg("#age-unit", S.ageUnit);
    });
    $("#age-unknown").addEventListener("change", (e) => {
      $("#age").disabled = e.target.checked;
      if (e.target.checked) { $("#age").value = ""; showError($("#age-error"), ""); }
    });
    $("#city").addEventListener("change", cityToRegion);
    $("#city").addEventListener("input", cityToRegion);

    $("#edit-btn").addEventListener("click", () => show("form"));
    $("#new-btn").addEventListener("click", newPatient);
  }

  async function boot() {
    bind();
    applyLang();
    try {
      const me = await api("/api/auth/me", { quiet401: true });
      await onAuthed(me);
    } catch (e) {
      toLogin(e.status === 401 ? "" : errMsg(e));
    }
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
