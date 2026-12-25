/**
 * FiveM Car Studio — Frontend Controller (Arabic RTL / English LTR)
 */

const I18N = {
  ar: {
    appSubtitle: "محول سيارات Blender و 3D إلى فايف إم تلقائياً",
    trySample: "سيارة تجريبية",
    trySampleFull: "تجربة سيارة رياضية جاهزة",
    openModel: "فتح مجسم 3D",
    dropTitle: "اسحب وأفلت ملف السيارة هنا",
    dropSub: "يدعم ملفات Blender (.blend) و FBX و OBJ و GLB و GLTF و DAE و STL",
    chooseFile: "اختيار ملف من الجهاز",
    binaryReadyDesc: "تم تجهيز الملف للتحويل التلقائي عبر Blender + Sollumz. اضبط الاسم والفيزياء ثم اضغط تحويل.",
    camIso: "منظور",
    camFront: "أمام",
    camSide: "جانب",
    camRear: "خلف",
    camTop: "علوي",
    colorParts: "ألوان القطع",
    wireframe: "شبكة",
    boneMarkers: "العظام",
    statFile: "الملف",
    statTris: "المضلعات",
    statParts: "القطع",
    statTex: "الخامات",
    statDim: "الأبعاد",
    analyzing: "جاري تحليل المجسم واكتشاف القطع...",
    tabModel: "الموديل والقطع",
    tabHandling: "الفيزياء",
    tabExport: "التصدير",
    tabTools: "الأدوات",
    identityTitle: "بيانات السيارة في FiveM",
    lblSpawn: "اسم الرسبنة (Spawn)",
    lblDisplay: "اسم العرض",
    lblMake: "الشركة المصنّعة",
    lblAuthor: "اسم المطور",
    transformTitle: "الحجم والاتجاه (GTA V)",
    autoFit: "ضبط تلقائي",
    lblScale: "معامل الحجم",
    lblRotate: "تدوير المحور Z",
    partsTitle: "القطع والعظام المكتشفة",
    noPartsYet: "حمّل مجسم 3D لعرض القطع وتوزيع العظام تلقائياً.",
    presetTitle: "فئة السيارة",
    tuningTitle: "تعديل الفيزياء (handling.meta)",
    reset: "إعادة ضبط",
    lblDrive: "نظام الدفع",
    lblAudio: "صوت المحرك (GTA Audio)",
    exportOptsTitle: "إعدادات التصدير التلقائي",
    lblTexSize: "أقصى دقة للخامات (DDS)",
    lblLod: "نسبة LOD الخفيفة",
    convertBtn: "تحويل تلقائي إلى فايف إم",
    converting: "جاري التحويل وتجهيز ملفات FiveM...",
    copy: "نسخ",
    copied: "تم!",
    spawnCmdLabel: "أمر الرسبنة",
    downloadZip: "تحميل حزمة FiveM (.ZIP)",
    openFolder: "فتح المجلد",
    generatedFilesTitle: "الملفات المُنشأة",
    consoleTitle: "سجل التحويل",
    historyTitle: "التحويلات السابقة",
    toolsStatusTitle: "حالة الأدوات المساعدة",
    rescan: "إعادة الفحص",
    toolsExplain: "يُنشئ التطبيق ملفات FiveM (.meta و fxmanifest.lua و .dds و .yft.xml و .ytd.xml) تلقائياً فوراً. وعند توفر Blender + Sollumz + CodeWalker على جهازك يقوم بتصدير ملفات .yft و .ytd الثنائية تلقائياً أيضاً.",
    pathsTitle: "مسارات الأدوات (اختياري)",
    saveSettings: "حفظ الإعدادات",
    modeFullAuto: "وضع التحويل الكامل (.yft/.ytd)",
    modeBlenderReady: "Blender جاهز + حزمة السكربتات",
    modePackage: "وضع الحزمة + السكربتات الجاهزة",
    found: "جاهز",
    missing: "غير مثبت",
    download: "تحميل",
    doneTitle: "تم تجهيز حزمة السيارة لـ FiveM بنجاح!",
    noHistory: "لا توجد تحويلات سابقة بعد.",
    slTopSpeed: "السرعة القصوى",
    slAccel: "التسارع",
    slBrake: "قوة الفرامل",
    slTraction: "الثبات (Grip)",
    slMass: "الوزن (kg)",
    slSuspension: "ارتفاع التعليق",
    slSteering: "زاوية الدركسون",
  },
  en: {
    appSubtitle: "Auto-convert Blender & 3D cars into FiveM resources",
    trySample: "Sample Car",
    trySampleFull: "Try Sample Sports Car",
    openModel: "Open 3D Model",
    dropTitle: "Drag & Drop Your Car Model Here",
    dropSub: "Supports Blender (.blend), FBX, OBJ, GLB, GLTF, DAE, and STL",
    chooseFile: "Browse File",
    binaryReadyDesc: "Ready for automated conversion via Blender + Sollumz. Configure name & handling, then click Convert.",
    camIso: "Iso",
    camFront: "Front",
    camSide: "Side",
    camRear: "Rear",
    camTop: "Top",
    colorParts: "Part Colors",
    wireframe: "Wireframe",
    boneMarkers: "Bones",
    statFile: "File",
    statTris: "Triangles",
    statParts: "Parts",
    statTex: "Textures",
    statDim: "Size (m)",
    analyzing: "Analyzing mesh & detecting vehicle parts...",
    tabModel: "Model & Parts",
    tabHandling: "Handling",
    tabExport: "Export",
    tabTools: "Tools",
    identityTitle: "FiveM Vehicle Identity",
    lblSpawn: "Spawn Name",
    lblDisplay: "Display Name",
    lblMake: "Manufacturer",
    lblAuthor: "Author",
    transformTitle: "Scale & Orientation (GTA V)",
    autoFit: "Auto-Fit",
    lblScale: "Scale Factor",
    lblRotate: "Rotate Z Axis",
    partsTitle: "Detected Parts & Bones",
    noPartsYet: "Load a 3D model to inspect & assign vehicle bones.",
    presetTitle: "Vehicle Class Preset",
    tuningTitle: "Physics Tuning (handling.meta)",
    reset: "Reset",
    lblDrive: "Drivetrain",
    lblAudio: "Audio Hash (GTA)",
    exportOptsTitle: "Export Settings",
    lblTexSize: "Max Texture Size (DDS)",
    lblLod: "LOD Decimate Ratio",
    convertBtn: "Auto-Convert to FiveM",
    converting: "Converting & building FiveM resource...",
    copy: "Copy",
    copied: "Done!",
    spawnCmdLabel: "Spawn Cmd",
    downloadZip: "Download FiveM (.ZIP)",
    openFolder: "Open Folder",
    generatedFilesTitle: "Generated Files",
    consoleTitle: "Conversion Log",
    historyTitle: "Recent Conversions",
    toolsStatusTitle: "External Tools Status",
    rescan: "Rescan",
    toolsExplain: "Meta files, fxmanifest.lua, DDS textures, and CodeWalker XML blueprints are generated instantly. When Blender + Sollumz + CodeWalker are installed, binary .yft/.ytd compile runs automatically too.",
    pathsTitle: "Tool Paths (Optional)",
    saveSettings: "Save Settings",
    modeFullAuto: "Full Auto (.yft/.ytd)",
    modeBlenderReady: "Blender Ready + Scripts",
    modePackage: "Package + Script Mode",
    found: "Ready",
    missing: "Missing",
    download: "Get",
    doneTitle: "FiveM vehicle package built successfully!",
    noHistory: "No conversions yet.",
    slTopSpeed: "Top Speed",
    slAccel: "Acceleration",
    slBrake: "Brake Force",
    slTraction: "Traction (Grip)",
    slMass: "Mass (kg)",
    slSuspension: "Suspension Height",
    slSteering: "Steering Lock",
  },
};

const SLIDER_SPECS = [
  { key: "fInitialDriveMaxFlatVel", labelKey: "slTopSpeed", min: 95, max: 220, step: 1 },
  { key: "fInitialDriveForce", labelKey: "slAccel", min: 0.16, max: 0.65, step: 0.01 },
  { key: "fBrakeForce", labelKey: "slBrake", min: 0.4, max: 1.8, step: 0.02 },
  { key: "fTractionCurveMax", labelKey: "slTraction", min: 1.4, max: 3.4, step: 0.05 },
  { key: "fMass", labelKey: "slMass", min: 900, max: 3500, step: 25 },
  { key: "fSuspensionRaise", labelKey: "slSuspension", min: -0.08, max: 0.22, step: 0.01 },
  { key: "fSteeringLock", labelKey: "slSteering", min: 28, max: 60, step: 1 },
];

const state = {
  lang: "ar",
  bootstrap: null,
  currentFilePath: "",
  preview: null,
  partOverrides: {},
  partColorMap: {},
  activePreset: "SPORT",
  handlingValues: {},
  lastResult: null,
};

let viewer = null;

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
}

function applyLanguage(lang) {
  state.lang = lang;
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  document.getElementById("btnLangToggle").textContent = lang === "ar" ? "EN" : "عربي";
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const k = el.getAttribute("data-i18n");
    if (k) el.textContent = t(k);
  });
  if (state.bootstrap) {
    renderToolsStatus(state.bootstrap.tools);
    renderPresets();
    renderHandlingSliders();
    renderPartsList();
  }
  if (state.lastResult) {
    renderResult(state.lastResult);
    document.getElementById("progressText").textContent = `${t("doneTitle")} (${state.lastResult.elapsedSec}s)`;
  }
  const driveSel = document.getElementById("selDriveType");
  if (driveSel) {
    const labels = state.lang === "ar"
      ? ["دفع خلفي (RWD)", "دفع رباعي (AWD)", "دفع أمامي (FWD)"]
      : ["Rear-Wheel (RWD)", "All-Wheel (AWD)", "Front-Wheel (FWD)"];
    Array.from(driveSel.options).forEach((opt, i) => {
      if (labels[i]) opt.textContent = labels[i];
    });
  }
  const texSel = document.getElementById("selTexSize");
  if (texSel) {
    const tLabels = state.lang === "ar"
      ? ["512 px (خفيف جداً)", "1024 px (موصى به)", "2048 px (دقة عالية)"]
      : ["512 px (Lightweight)", "1024 px (Recommended)", "2048 px (High Res)"];
    Array.from(texSel.options).forEach((opt, i) => {
      if (tLabels[i]) opt.textContent = tLabels[i];
    });
  }
  const lodSel = document.getElementById("inpLodRatio");
  if (lodSel) {
    const lLabels = state.lang === "ar"
      ? ["75% (تفاصيل عالية)", "55% (متوازن)", "35% (أداء عالي)"]
      : ["75% (High Detail)", "55% (Balanced)", "35% (Performance)"];
    Array.from(lodSel.options).forEach((opt, i) => {
      if (lLabels[i]) opt.textContent = lLabels[i];
    });
  }
}

function switchTab(tabName) {
  document.querySelectorAll(".tab-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === tabName);
  });
  document.querySelectorAll(".tab-panel").forEach((p) => {
    p.classList.toggle("active", p.id === `panel-${tabName}`);
  });
}

function appendLog(level, msg) {
  const box = document.getElementById("consoleLog");
  const now = new Date().toTimeString().slice(0, 8);
  const line = document.createElement("div");
  line.className = `log-line ${level}`;
  line.textContent = `[${now}] ${msg}`;
  box.appendChild(line);
  box.scrollTop = box.scrollHeight;
}

function sanitizeSpawn(raw) {
  let clean = (raw || "")
    .toLowerCase()
    .replace(/\.[a-z0-9]+$/, "")
    .replace(/[^a-z0-9_]+/g, "_")
    .replace(/^_+|_+$/g, "");
  if (!clean) clean = "customcar";
  if (/^\d/.test(clean)) clean = "v_" + clean;
  return clean.slice(0, 16);
}

function setLoading(show, textKey = "analyzing") {
  const ov = document.getElementById("loadingOverlay");
  ov.classList.toggle("hidden", !show);
  if (show) {
    document.getElementById("loadingText").textContent = t(textKey);
  }
}

async function fetchBootstrap() {
  const res = await fetch("/api/bootstrap");
  const data = await res.json();
  state.bootstrap = data;
  state.partColorMap = {};
  (data.partsTaxonomy || []).forEach((p) => {
    state.partColorMap[p.id] = p.color;
  });

  // Load saved settings into Tools tab inputs
  document.getElementById("cfgBlender").value = data.settings.blender_path || "";
  document.getElementById("cfgSollumz").value = data.settings.sollumz_path || "";
  document.getElementById("cfgCodewalker").value = data.settings.codewalker_dir || "";
  document.getElementById("cfgTexconv").value = data.settings.texconv_path || "";
  document.getElementById("selTexSize").value = String(data.settings.default_texture_size || 1024);

  applyLanguage(data.settings.language || "ar");
  selectPreset("SPORT");
  fetchHistory();
}

function renderToolsStatus(tools) {
  const modeDot = document.getElementById("modeDot");
  const modeLabel = document.getElementById("modeLabel");
  if (tools.mode === "full_auto") {
    modeDot.className = "dot ok";
    modeLabel.textContent = t("modeFullAuto");
  } else if (tools.mode === "blender_ready") {
    modeDot.className = "dot info";
    modeLabel.textContent = t("modeBlenderReady");
  } else {
    modeDot.className = "dot";
    modeLabel.textContent = t("modePackage");
  }

  const list = document.getElementById("toolsList");
  const items = [
    {
      name: "Blender (3.6 / 4.x)",
      found: tools.blender.found,
      sub: tools.blender.found ? (tools.blender.version || tools.blender.path) : (state.lang === "ar" ? "للتعديل التلقائي وتجهيز ملفات .blend و .fbx" : "Headless rig & .blend/.fbx import"),
      url: tools.blender.url,
    },
    {
      name: "Sollumz Addon",
      found: tools.sollumz.found,
      sub: tools.sollumz.found ? tools.sollumz.path : (state.lang === "ar" ? "لتصدير .yft.xml الكامل من داخل Blender" : "Exports full .yft.xml inside Blender"),
      url: tools.sollumz.url,
    },
    {
      name: "CodeWalker (Core DLL)",
      found: tools.codewalker.found,
      sub: tools.codewalker.found ? tools.codewalker.dll : (state.lang === "ar" ? "لتحويل .yft.xml / .ytd.xml إلى ملفات ثنائية" : "Compiles XML into binary .yft / .ytd"),
      url: tools.codewalker.url,
    },
    {
      name: "DirectXTex (texconv.exe)",
      found: tools.texconv.found,
      sub: tools.texconv.found ? tools.texconv.path : (state.lang === "ar" ? "اختياري — ضغط DXT1/DXT5 احترافي (يوجد بديل مدمج)" : "Optional BC1/BC3 compression (built-in DDS active)"),
      url: tools.texconv.url,
    },
  ];
  list.innerHTML = items.map((it) => `
    <div class="tool-card">
      <div class="tool-card-info">
        <strong>${it.name}</strong>
        <span>${it.sub}</span>
      </div>
      <div style="display:flex;align-items:center;gap:8px">
        <span class="tool-badge ${it.found ? "ok" : "miss"}">${it.found ? t("found") : t("missing")}</span>
        ${it.found ? "" : `<a href="${it.url}" target="_blank" rel="noreferrer">${t("download")}</a>`}
      </div>
    </div>
  `).join("");
}

function renderPresets() {
  if (!state.bootstrap) return;
  const grid = document.getElementById("presetGrid");
  grid.innerHTML = "";
  Object.entries(state.bootstrap.presets).forEach(([key, preset]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `preset-btn ${state.activePreset === key ? "active" : ""}`;
    btn.textContent = state.lang === "ar" ? preset.label_ar.split(" (")[0] : preset.label_en.split(" /")[0];
    btn.addEventListener("click", () => selectPreset(key));
    grid.appendChild(btn);
  });
}

function selectPreset(key) {
  if (!state.bootstrap || !state.bootstrap.presets[key]) return;
  state.activePreset = key;
  const p = state.bootstrap.presets[key];
  state.handlingValues = {
    fInitialDriveMaxFlatVel: p.fInitialDriveMaxFlatVel,
    fInitialDriveForce: p.fInitialDriveForce,
    fBrakeForce: p.fBrakeForce,
    fTractionCurveMax: p.fTractionCurveMax,
    fMass: p.fMass,
    fSuspensionRaise: p.fSuspensionRaise,
    fSteeringLock: p.fSteeringLock,
    fDriveBiasFront: p.fDriveBiasFront,
  };
  document.getElementById("inpAudioHash").value = p.audioNameHash || "ELEGY";
  document.getElementById("selDriveType").value =
    p.fDriveBiasFront >= 0.8 ? "1.0" : p.fDriveBiasFront >= 0.15 ? "0.35" : "0.0";
  renderPresets();
  renderHandlingSliders();
}

function renderHandlingSliders() {
  const container = document.getElementById("handlingSliders");
  container.innerHTML = "";
  SLIDER_SPECS.forEach((spec) => {
    const val = state.handlingValues[spec.key] ?? spec.min;
    const row = document.createElement("div");
    row.className = "slider-row";
    row.innerHTML = `
      <div class="slider-head">
        <span>${t(spec.labelKey)}</span>
        <strong id="val_${spec.key}">${Number(val).toFixed(spec.step < 1 ? 2 : 0)}</strong>
      </div>
      <input type="range" min="${spec.min}" max="${spec.max}" step="${spec.step}" value="${val}" />
    `;
    const input = row.querySelector("input");
    const out = row.querySelector("strong");
    input.addEventListener("input", () => {
      const nv = parseFloat(input.value);
      state.handlingValues[spec.key] = nv;
      out.textContent = nv.toFixed(spec.step < 1 ? 2 : 0);
    });
    container.appendChild(row);
  });
}

function handleModelLoaded(data) {
  state.currentFilePath = data.filePath;
  state.preview = data.preview;
  state.partOverrides = {};
  state.lastResult = null;
  document.getElementById("resultSection").classList.add("hidden");

  const pv = data.preview;
  const stem = pv.fileName.replace(/\.[^/.]+$/, "");
  const spawn = sanitizeSpawn(stem);
  document.getElementById("inpSpawnName").value = spawn;
  document.getElementById("inpDisplayName").value = stem.replace(/[_-]+/g, " ").toUpperCase().slice(0, 18);
  document.getElementById("inpScale").value = String(pv.suggestedScale || 1.0);
  document.getElementById("inpRotateZ").value = pv.detectedForwardAxis === "+X" ? "90" : "0";
  document.getElementById("btnConvert").disabled = false;

  document.getElementById("emptyState").classList.add("hidden");

  if (pv.parts && pv.parts.length > 0) {
    document.getElementById("binaryState").classList.add("hidden");
    document.getElementById("vpControls").classList.remove("hidden");
    document.getElementById("vpStats").classList.remove("hidden");
    viewer.rotateModelZ = parseFloat(document.getElementById("inpRotateZ").value) || 0;
    viewer.setModel(pv, state.partColorMap);
  } else {
    viewer.setModel(null, state.partColorMap);
    document.getElementById("vpControls").classList.add("hidden");
    document.getElementById("vpStats").classList.add("hidden");
    document.getElementById("binaryState").classList.remove("hidden");
    document.getElementById("binaryExtBadge").textContent = pv.extension.toUpperCase();
    document.getElementById("binaryFileName").textContent = pv.fileName;
    document.getElementById("binaryNotes").innerHTML = (pv.notes || []).map((n) => `<div>${n}</div>`).join("");
  }

  // Stats
  document.getElementById("statFileName").textContent = pv.fileName;
  document.getElementById("statTris").textContent = pv.totalTriangles ? pv.totalTriangles.toLocaleString() : "Blender";
  document.getElementById("statParts").textContent = String(pv.parts.length || 0);
  document.getElementById("statTex").textContent = String((pv.textures || []).length);
  document.getElementById("statDim").textContent = pv.dimensions && pv.dimensions[0]
    ? `${pv.dimensions[0].toFixed(2)}×${pv.dimensions[1].toFixed(2)}×${pv.dimensions[2].toFixed(2)}`
    : "—";

  // Warnings/notes bar
  const alertsBar = document.getElementById("modelAlerts");
  const msgs = [...(pv.warnings || []), ...(pv.notes || [])];
  if (msgs.length) {
    alertsBar.textContent = msgs.join(" • ");
    alertsBar.classList.remove("hidden");
  } else {
    alertsBar.classList.add("hidden");
  }

  renderPartsList();
  appendLog("ok", state.lang === "ar"
    ? `تم تحميل ${pv.fileName} (${pv.parts.length} قطعة، ${pv.totalTriangles.toLocaleString()} مثلث).`
    : `Loaded ${pv.fileName} (${pv.parts.length} parts, ${pv.totalTriangles.toLocaleString()} tris).`);
}

function renderPartsList() {
  const list = document.getElementById("partsList");
  const badge = document.getElementById("partsCountBadge");
  if (!state.preview || !state.preview.parts || state.preview.parts.length === 0) {
    badge.textContent = "0";
    list.innerHTML = `<div class="muted-empty">${t("noPartsYet")}</div>`;
    return;
  }

  const taxonomy = state.bootstrap?.partsTaxonomy || [];
  badge.textContent = String(state.preview.parts.length);
  list.innerHTML = "";

  state.preview.parts.forEach((part) => {
    const assigned = state.partOverrides[part.name] || part.gtaPart;
    const color = state.partColorMap[assigned] || part.color;
    const row = document.createElement("div");
    row.className = `part-row ${viewer?.selectedPart === part.name ? "selected" : ""}`;
    row.innerHTML = `
      <span class="part-swatch" style="background:${color}"></span>
      <div class="part-meta">
        <div class="part-name" title="${part.name}">${part.name}</div>
        <div class="part-sub">${part.trianglesCount.toLocaleString()} tris</div>
      </div>
      <select>
        ${taxonomy.map((tx) => `<option value="${tx.id}" ${tx.id === assigned ? "selected" : ""}>${state.lang === "ar" ? tx.label_ar : tx.label_en}</option>`).join("")}
      </select>
    `;
    const sel = row.querySelector("select");
    sel.addEventListener("click", (e) => e.stopPropagation());
    sel.addEventListener("change", () => {
      state.partOverrides[part.name] = sel.value;
      viewer.partOverrides[part.name] = sel.value;
      row.querySelector(".part-swatch").style.background = state.partColorMap[sel.value] || "#94a3b8";
      viewer.requestRender();
    });
    row.addEventListener("click", () => {
      viewer.selectedPart = viewer.selectedPart === part.name ? null : part.name;
      viewer.requestRender();
      renderPartsList();
    });
    list.appendChild(row);
  });
}

async function uploadFile(file) {
  if (!file) return;
  setLoading(true, "analyzing");
  const fd = new FormData();
  fd.append("file", file);
  try {
    const res = await fetch("/api/upload", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Upload failed");
    handleModelLoaded(data);
  } catch (err) {
    appendLog("fail", err.message);
    alert(err.message);
  } finally {
    setLoading(false);
  }
}

async function loadSampleCar() {
  setLoading(true, "analyzing");
  try {
    const res = await fetch("/api/load-sample", { method: "POST" });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Sample load failed");
    handleModelLoaded(data);
  } catch (err) {
    appendLog("fail", err.message);
  } finally {
    setLoading(false);
  }
}

async function runConvert() {
  if (!state.currentFilePath) return;
  switchTab("export");

  const btn = document.getElementById("btnConvert");
  const pWrap = document.getElementById("progressWrap");
  const pFill = document.getElementById("progressFill");
  const pText = document.getElementById("progressText");

  btn.disabled = true;
  pWrap.classList.remove("hidden");
  pFill.style.width = "22%";
  pText.textContent = t("converting");

  const handlingPayload = {
    ...state.handlingValues,
    fDriveBiasFront: parseFloat(document.getElementById("selDriveType").value),
  };

  const payload = {
    file_path: state.currentFilePath,
    spawn_name: sanitizeSpawn(document.getElementById("inpSpawnName").value || "customcar"),
    display_name: document.getElementById("inpDisplayName").value || "Custom Car",
    make_name: document.getElementById("inpMake").value || "CUSTOM",
    author: document.getElementById("inpAuthor").value || "FiveM Car Studio",
    preset: state.activePreset,
    audio_hash: document.getElementById("inpAudioHash").value || "",
    handling: handlingPayload,
    part_overrides: state.partOverrides,
    scale_factor: parseFloat(document.getElementById("inpScale").value) || 1.0,
    rotate_z_deg: parseFloat(document.getElementById("inpRotateZ").value) || 0.0,
    max_tex_size: parseInt(document.getElementById("selTexSize").value, 10) || 1024,
    lod_ratio: parseFloat(document.getElementById("inpLodRatio").value) || 0.55,
    create_zip: true,
  };

  try {
    pFill.style.width = "58%";
    const res = await fetch("/api/convert", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Conversion failed");

    pFill.style.width = "100%";
    pText.textContent = `${t("doneTitle")} (${data.elapsedSec}s)`;
    state.lastResult = data;

    (data.logs || []).forEach((lg) => {
      appendLog(lg.level, state.lang === "ar" ? lg.ar : lg.en);
    });

    renderResult(data);
    fetchHistory();
  } catch (err) {
    pFill.style.width = "100%";
    pText.textContent = err.message;
    appendLog("fail", err.message);
  } finally {
    btn.disabled = false;
  }
}

function renderResult(data) {
  document.getElementById("resultSection").classList.remove("hidden");
  document.getElementById("resultTitle").textContent = t("doneTitle");
  document.getElementById("resultSubtitle").textContent =
    `${data.spawnName} • ${data.files.length} files • ${data.elapsedSec}s`;
  document.getElementById("cmdEnsure").textContent = data.ensureCommand;
  document.getElementById("cmdSpawn").textContent = data.spawnCommand;

  const dl = document.getElementById("btnDownloadZip");
  dl.href = data.zipDownloadUrl || "#";
  dl.setAttribute("download", data.zipFileName || `${data.spawnName}_fivem.zip`);

  const checksEl = document.getElementById("validationChecks");
  checksEl.innerHTML = (data.validation?.checks || []).map((c) => {
    const icon = c.status === "pass" ? "✓" : c.status === "warn" ? "!" : c.status === "fail" ? "✕" : "i";
    const msg = state.lang === "ar" ? c.msg_ar : c.msg_en;
    return `<div class="check-item ${c.status}"><strong>${icon}</strong><span>${msg}</span></div>`;
  }).join("");

  const filesEl = document.getElementById("generatedFilesList");
  filesEl.innerHTML = (data.files || []).map((f) => `<li>${f.path}<span>${f.size_kb} KB</span></li>`).join("");
}

async function fetchHistory() {
  try {
    const res = await fetch("/api/history");
    const data = await res.json();
    const list = document.getElementById("historyList");
    if (!data.items || data.items.length === 0) {
      list.innerHTML = `<div class="muted-empty">${t("noHistory")}</div>`;
      return;
    }
    list.innerHTML = data.items.map((it) => `
      <div class="history-item">
        <div>
          <div class="mono">${it.spawnName}</div>
          <div class="part-sub">${it.sizeKb} KB</div>
        </div>
        <a class="btn btn-subtle" href="${it.downloadUrl}" download>ZIP</a>
      </div>
    `).join("");
  } catch (_) {}
}

async function saveToolSettings() {
  const payload = {
    language: state.lang,
    blender_path: document.getElementById("cfgBlender").value.trim(),
    sollumz_path: document.getElementById("cfgSollumz").value.trim(),
    codewalker_dir: document.getElementById("cfgCodewalker").value.trim(),
    texconv_path: document.getElementById("cfgTexconv").value.trim(),
    default_texture_size: parseInt(document.getElementById("selTexSize").value, 10) || 1024,
  };
  const res = await fetch("/api/settings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  state.bootstrap.settings = data.settings;
  state.bootstrap.tools = data.tools;
  renderToolsStatus(data.tools);
  appendLog("ok", state.lang === "ar" ? "تم حفظ إعدادات الأدوات." : "Tool settings saved.");
}

function init() {
  viewer = new CarViewer3D(document.getElementById("carCanvas"));

  // Tabs
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  // Top actions
  document.getElementById("btnLangToggle").addEventListener("click", () => {
    applyLanguage(state.lang === "ar" ? "en" : "ar");
  });
  document.getElementById("btnToolStatus").addEventListener("click", () => switchTab("tools"));
  document.getElementById("btnLoadSample").addEventListener("click", loadSampleCar);
  document.getElementById("btnSampleEmpty").addEventListener("click", loadSampleCar);

  // File inputs
  ["fileInputTop", "fileInputDrop"].forEach((id) => {
    document.getElementById(id).addEventListener("change", (e) => {
      if (e.target.files && e.target.files[0]) uploadFile(e.target.files[0]);
      e.target.value = "";
    });
  });

  // Drag & Drop
  const dz = document.getElementById("dropZone");
  ["dragenter", "dragover"].forEach((ev) => {
    dz.addEventListener(ev, (e) => {
      e.preventDefault();
      dz.classList.add("drag-over");
    });
  });
  ["dragleave", "drop"].forEach((ev) => {
    dz.addEventListener(ev, (e) => {
      e.preventDefault();
      dz.classList.remove("drag-over");
    });
  });
  dz.addEventListener("drop", (e) => {
    const file = e.dataTransfer?.files?.[0];
    if (file) uploadFile(file);
  });

  // Viewport controls
  document.querySelectorAll("[data-cam]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-cam]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      viewer.setCameraPreset(btn.dataset.cam);
    });
  });
  document.getElementById("btnColorParts").addEventListener("click", (e) => {
    viewer.colorByPart = !viewer.colorByPart;
    e.currentTarget.classList.toggle("active", viewer.colorByPart);
    viewer.requestRender();
  });
  document.getElementById("btnWireframe").addEventListener("click", (e) => {
    viewer.wireframe = !viewer.wireframe;
    e.currentTarget.classList.toggle("active", viewer.wireframe);
    viewer.requestRender();
  });
  document.getElementById("btnBones").addEventListener("click", (e) => {
    viewer.showBones = !viewer.showBones;
    e.currentTarget.classList.toggle("active", viewer.showBones);
    viewer.requestRender();
  });

  // Transform controls
  document.getElementById("btnAutoScale").addEventListener("click", () => {
    if (state.preview) {
      document.getElementById("inpScale").value = String(state.preview.suggestedScale || 1.0);
    }
  });
  document.getElementById("inpRotateZ").addEventListener("change", (e) => {
    viewer.rotateModelZ = parseFloat(e.target.value) || 0;
    viewer.requestRender();
  });

  // Handling & Export
  document.getElementById("btnResetHandling").addEventListener("click", () => selectPreset(state.activePreset));
  document.getElementById("btnConvert").addEventListener("click", runConvert);
  document.getElementById("btnOpenFolder").addEventListener("click", async () => {
    if (!state.lastResult?.resourceDir) return;
    await fetch("/api/open-folder", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: state.lastResult.resourceDir }),
    });
  });

  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = document.getElementById(btn.dataset.copy);
      if (!target) return;
      navigator.clipboard?.writeText(target.textContent);
      const old = btn.textContent;
      btn.textContent = t("copied");
      setTimeout(() => { btn.textContent = old; }, 1200);
    });
  });

  // Tools tab
  document.getElementById("btnSaveSettings").addEventListener("click", saveToolSettings);
  document.getElementById("btnRescanTools").addEventListener("click", async () => {
    const res = await fetch("/api/tools");
    const tools = await res.json();
    state.bootstrap.tools = tools;
    renderToolsStatus(tools);
  });

  fetchBootstrap();
}

window.addEventListener("DOMContentLoaded", init);
