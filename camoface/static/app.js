import {tr, localize, getLanguage, setLanguage} from './i18n.js';
import {showHelp} from './help.js';

const $ = id => document.getElementById(id);
const settingsKey = 'camo-settings';
const defaults = {
  version: 4, device: '', poseModel: 'n', swapModel: 'hyperswap_1a_256', swapPath: '', maxYaw: '', maxPitch: '',
  detectSize: 1280, audio: 'keep', analysisFps: 10, exportFps: 10, lineDrawing: false, lineStyle: 'canny', lineBackground: false, pitch: 0,
  tracking: {tracker: 'bytetrack', conf: .25, iou: .45, imgsz: 640, track_high_thresh: .5, track_low_thresh: .1,
             new_track_thresh: .6, track_buffer: 30, match_thresh: .8},
};
const trackingFields = Object.keys(defaults.tracking);
let settings = loadSettings();
let state = {devices: [], faces: [], swap_models: []};
let media = null;       // {id, name, kind, url, path, output_dir}
let analysis = null;    // summary from the server
let people = {};        // track id -> {mode, face, mosaic_blocks}
let statusMessage = () => '';
let progressMessage = () => '';
const activeJobs = new Set();

function loadSettings() {
  try {
    const saved = JSON.parse(localStorage.getItem(settingsKey) || '{}');
    if ((saved.version || 1) < 2) {  // 顔の向きの上限は既定で「なし」に変わった
      delete saved.maxYaw;
      delete saved.maxPitch;
    }
    // 線画の細かさと太さの設定はなくなり、線画の種類を選ぶ形になった
    delete saved.lineDetail;
    delete saved.lineWidth;
    return {...defaults, ...saved, version: defaults.version, tracking: {...defaults.tracking, ...(saved.tracking || {})}};
  } catch {
    return structuredClone(defaults);
  }
}
const saveSettings = () => localStorage.setItem(settingsKey, JSON.stringify(settings));

function status(message, params, error = false) {
  statusMessage = typeof message === 'function' ? message : () => (message ? tr(message, params) : '');
  $('status').textContent = statusMessage();
  $('status').classList.toggle('error', error);
}

async function request(url, options) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw Error(data.error || response.statusText);
  return data;
}
const post = (url, body) => request(url, {method: 'POST', headers: {'Content-Type': 'application/json'},
                                          body: JSON.stringify(body)});

// ---- Jobs -------------------------------------------------------------------------------------
function showProgress(value, message, params) {
  $('progressRow').hidden = value === null;
  if (value === null) return;
  $('progress').value = value;
  progressMessage = () => `${tr(message, params)} · ${Math.round(value * 100)}%`;
  $('progressText').textContent = progressMessage();
}

function updateBusy() {
  const busy = activeJobs.size > 0;
  $('cancelJobs').hidden = !busy;
  $('analyze').disabled = busy || !media;
  $('export').disabled = busy || !analysis || !analysis.tracks.length;
  $('openPath').disabled = busy;
  $('file').disabled = busy;
}

async function waitForJob(job) {
  activeJobs.add(job);
  updateBusy();
  try {
    let jobState;
    do {
      await new Promise(resolve => setTimeout(resolve, 500));
      jobState = await request('/api/jobs/' + job);
      showProgress(jobState.progress, jobState.stage, jobState.params);
    } while (jobState.result === undefined && !jobState.error);
    if (jobState.cancelled) throw Object.assign(Error(tr('Stopped')), {cancelled: true});
    if (jobState.error) throw Object.assign(Error(jobState.error), {warnings: jobState.warnings});
    return jobState;
  } finally {
    activeJobs.delete(job);
    updateBusy();
  }
}

$('cancelJobs').onclick = () => Promise.all([...activeJobs].map(job =>
  request('/api/jobs/' + job + '/cancel', {method: 'POST'}).catch(() => null)));

// ---- Opening media ----------------------------------------------------------------------------
function showMedia(target, item) {
  target.replaceChildren();
  const element = document.createElement(item.kind === 'video' ? 'video' : 'img');
  element.src = item.url;
  if (item.kind === 'video') {
    element.controls = true;
    element.preload = 'metadata';
  } else {
    element.alt = item.name;
  }
  target.append(element);
}

function setMedia(item) {
  media = item;
  analysis = null;
  people = {};
  showMedia($('preview'), item);
  $('mediaInfo').textContent = tr('{name} · results are saved in {folder}', {name: item.name, folder: item.output_dir});
  $('localPath').value = item.path;
  $('result').hidden = true;
  $('summary').hidden = true;
  $('warnings').replaceChildren();
  for (const element of document.querySelectorAll('.video-only')) element.hidden = item.kind !== 'video';
  $('rangeStart').value = '';
  $('rangeEnd').value = '';
  fillMediaOptions();
  renderPeople();
  status('Opened. Press Analyze people.');
  updateBusy();
}

function upload(file) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open('POST', '/api/upload');
    xhr.setRequestHeader('X-Filename', encodeURIComponent(file.name));
    xhr.upload.onprogress = event => event.lengthComputable &&
      showProgress(event.loaded / event.total, 'Uploading {name}', {name: file.name});
    xhr.onload = () => {
      let data = {};
      try { data = JSON.parse(xhr.responseText); } catch { /* not JSON */ }
      if (xhr.status === 200) resolve(data); else reject(Error(data.error || xhr.statusText));
    };
    xhr.onerror = () => reject(Error(tr('The upload was interrupted.')));
    xhr.send(file);
  });
}

async function openFile(file) {
  if (!file || activeJobs.size) return;
  try {
    status('');
    setMedia(await upload(file));
  } catch (error) {
    status(() => error.message, null, true);
  } finally {
    showProgress(null);
  }
}

$('file').onchange = () => { openFile($('file').files[0]); $('file').value = ''; };
$('openPath').onclick = async () => {
  const path = $('localPath').value.trim();
  if (!path) return;
  try {
    setMedia(await post('/api/open', {path}));
  } catch (error) {
    status(() => error.message, null, true);
  }
};
$('localPath').onkeydown = event => { if (event.key === 'Enter') $('openPath').click(); };

let dragDepth = 0;
const dragsFiles = event => [...(event.dataTransfer?.types || [])].includes('Files');
document.addEventListener('dragenter', event => { if (dragsFiles(event)) { dragDepth++; $('drop').hidden = false; } });
document.addEventListener('dragleave', event => { if (dragsFiles(event) && --dragDepth <= 0) { dragDepth = 0; $('drop').hidden = true; } });
document.addEventListener('dragover', event => { if (dragsFiles(event)) event.preventDefault(); });
document.addEventListener('drop', event => {
  if (!dragsFiles(event)) return;
  event.preventDefault();
  dragDepth = 0;
  $('drop').hidden = true;
  openFile(event.dataTransfer.files[0]);
});

// ---- Analysis ---------------------------------------------------------------------------------
// 動画の基本設定：範囲と FPS。FPS は既定 10、元の動画がそれより低ければ元の値。
const fpsLimit = () => media?.fps || 0;
const shownFps = wanted => {
  const limit = fpsLimit();
  return limit ? Math.min(Number(wanted) || 10, limit) : Number(wanted) || 10;
};
const roundFps = value => String(Math.round(value * 100) / 100);

function fillMediaOptions() {
  if (media?.kind !== 'video') return;
  for (const [id, key] of [['analysisFps', 'analysisFps'], ['exportFps', 'exportFps']]) {
    $(id).max = roundFps(fpsLimit());
    $(id).value = roundFps(shownFps(settings[key]));
  }
  $('rangeEnd').max = $('rangeStart').max = String(Math.round((media.duration || 0) * 1000) / 1000);
}

function readRange() {
  const start = $('rangeStart').value === '' ? 0 : Number($('rangeStart').value);
  const end = $('rangeEnd').value === '' ? null : Number($('rangeEnd').value);
  if (end !== null && end <= start) throw Error(tr('The end must be after the start.'));
  return {start, end};
}

function previewTime() {
  const video = $('preview').querySelector('video');
  return video ? Math.round(video.currentTime * 10) / 10 : null;
}
$('startHere').onclick = () => { const time = previewTime(); if (time !== null) $('rangeStart').value = time; };
$('endHere').onclick = () => { const time = previewTime(); if (time !== null) $('rangeEnd').value = time; };
for (const [id, key] of [['analysisFps', 'analysisFps'], ['exportFps', 'exportFps']]) {
  $(id).onchange = () => {
    const value = Number($(id).value);
    if (value > 0) { settings[key] = value; saveSettings(); }
    $(id).value = roundFps(shownFps(value > 0 ? value : settings[key]));
  };
}

$('analyze').onclick = async () => {
  if (!media) return;
  try {
    status('');
    const options = {id: media.id, model: settings.poseModel, device: currentDevice(), tracking: settings.tracking,
                     detect_size: settings.detectSize};
    if (media.kind === 'video') Object.assign(options, readRange(), {fps: Number($('analysisFps').value) || null});
    const {job} = await post('/api/analyze', options);
    const done = await waitForJob(job);
    analysis = done.result;
    const previous = people;
    people = {};
    for (const track of analysis.tracks)
      people[track.track_id] = previous[track.track_id] || {mode: 'face_swap', face: '', mosaic_blocks: 14};
    renderPeople();
    renderSummary();
    renderWarnings(done.warnings);
    status(analysis.tracks.length ? 'Choose how to anonymize each person, then press Anonymize.' : 'No people were detected.');
  } catch (error) {
    status(() => error.message, null, !error.cancelled);
  } finally {
    showProgress(null);
    updateBusy();
  }
};

function renderSummary() {
  const list = $('summary');
  list.replaceChildren();
  if (!analysis) { list.hidden = true; return; }
  const info = analysis.media;
  const rows = info.kind === 'image'
    ? [['Size', `${info.width} × ${info.height}`], ['People', analysis.tracks.length]]
    : [['Range', tr('{start}–{end} s', {start: (info.range?.start || 0).toFixed(1), end: (info.range?.end || 0).toFixed(1)})],
       ['Analysis FPS', roundFps(info.analysis_fps || info.fps)], ['Analyzed frames', analysis.frame_count ?? '—'],
       ['People', analysis.tracks.length], ['Filled gaps', analysis.interpolated_detections],
       ['Frames without people (blacked out)', analysis.blank_frames]];
  for (const [label, value] of rows) {
    const row = document.createElement('div');
    const term = document.createElement('dt');
    term.textContent = tr(label);
    const detail = document.createElement('dd');
    detail.textContent = value;
    row.append(term, detail);
    list.append(row);
  }
  list.hidden = false;
}

function renderWarnings(warnings = []) {
  $('warnings').replaceChildren(...warnings.map(message => {
    const line = document.createElement('p');
    line.textContent = tr(message);
    return line;
  }));
}

// ---- People -----------------------------------------------------------------------------------
const modeLabels = [['face_swap', 'Face swap'], ['mosaic', 'Mosaic'], ['blackout', 'Blackout'], ['none', 'Do not process']];

function renderPeople() {
  const list = $('people');
  list.replaceChildren();
  const tracks = analysis?.tracks || [];
  $('noPeople').hidden = tracks.length > 0;
  document.querySelector('.people-options').hidden = tracks.length === 0;  // 「全員」は人物がいるときだけ
  $('noPeople').textContent = tr(analysis ? 'No people were detected.' : 'Press Analyze people to find the people to anonymize.');
  const image = analysis?.media.kind === 'image';
  for (const track of tracks) {
    const config = people[track.track_id];
    const card = document.createElement('div');
    card.className = 'person';
    const head = document.createElement('div');
    head.className = 'person-head';
    const title = document.createElement('strong');
    title.textContent = tr('Person #{id}', {id: track.track_id});
    const count = document.createElement('small');
    count.textContent = image ? '' : tr('{count} frames', {count: track.frames});
    head.append(title, count);
    const thumb = document.createElement('img');
    thumb.className = 'thumb';
    thumb.src = track.thumbnail;
    thumb.alt = title.textContent;
    const select = document.createElement('select');
    select.setAttribute('aria-label', tr('Anonymization for person #{id}', {id: track.track_id}));
    for (const [value, label] of modeLabels) select.add(new Option(tr(label), value, false, config.mode === value));
    select.onchange = () => { config.mode = select.value; renderPeople(); };
    card.append(head, thumb, select);
    if (config.mode === 'face_swap') {
      const pick = document.createElement('button');
      pick.className = 'face-pick' + (config.face ? '' : ' missing');
      pick.title = tr('Choose the face to put in');
      if (config.face) {
        const face = document.createElement('img');
        face.src = '/face/' + encodeURIComponent(config.face);
        face.alt = '';
        pick.append(face);
      }
      const name = document.createElement('span');
      name.textContent = config.face ? faceLabel(config.face) : tr('Choose a face…');
      pick.append(name);
      pick.onclick = () => openFaces(config.face, chosen => { config.face = chosen; renderPeople(); });
      card.append(pick);
    } else if (config.mode === 'mosaic') {
      const label = document.createElement('label');
      label.textContent = tr('Mosaic blocks across the face: {count}', {count: config.mosaic_blocks});
      const range = document.createElement('input');
      range.type = 'range';
      range.min = 4; range.max = 40; range.value = config.mosaic_blocks;
      range.oninput = () => {
        config.mosaic_blocks = Number(range.value);
        label.firstChild.nodeValue = tr('Mosaic blocks across the face: {count}', {count: config.mosaic_blocks});
      };
      label.append(range);
      card.append(label);
    }
    list.append(card);
  }
}

$('allMode').onchange = () => {
  const mode = $('allMode').value;
  if (mode) for (const config of Object.values(people)) config.mode = mode;
  $('allMode').value = '';
  renderPeople();
};

// ---- Faces ------------------------------------------------------------------------------------
// 生成した顔のファイル名は {ルーツ}_{性別}{年齢}_{顔の形}.png（例: ea_f05_oval.png）。
const facePattern = /^(ea|sea|sa|mena|ssa|eu|latam|pi)_([mf])(\d{2})_([a-z]+)\.\w+$/;
const ancestries = {ea: 'East Asian', sea: 'Southeast Asian', sa: 'South Asian', mena: 'Middle Eastern or North African',
                    ssa: 'Sub-Saharan African', eu: 'European', latam: 'Latin American', pi: 'Pacific Islander'};
const genders = {m: 'Male', f: 'Female'};
const shapes = {oval: 'Oval', round: 'Round', square: 'Square', oblong: 'Oblong', heart: 'Heart-shaped', diamond: 'Diamond-shaped'};
const faceInfo = name => {
  const match = facePattern.exec(name);
  return match ? {ancestry: match[1], gender: match[2], age: String(Number(match[3])), shape: match[4]} : null;
};
function faceLabel(name) {
  const info = faceInfo(name);
  if (!info) return name;
  return [tr(ancestries[info.ancestry]), tr(genders[info.gender]), tr('{age} years', {age: info.age}),
          tr(shapes[info.shape] || info.shape)].join(' · ');
}

let faceChoice = null;
function fillFilters() {
  const parsed = state.faces.map(face => faceInfo(face.name)).filter(Boolean);
  const fill = (select, key, labels, sort) => {
    const current = select.value;
    const values = [...new Set(parsed.map(info => info[key]))].sort(sort);
    select.replaceChildren(new Option(tr('All'), ''));
    for (const value of values) select.add(new Option(labels ? tr(labels[value] || value) : tr('{age} years', {age: value}), value));
    if (values.includes(current)) select.value = current;
  };
  const order = list => (a, b) => list.indexOf(a) - list.indexOf(b);
  fill($('filterAncestry'), 'ancestry', ancestries, order(Object.keys(ancestries)));
  fill($('filterGender'), 'gender', genders, order(Object.keys(genders)));
  fill($('filterAge'), 'age', null, (a, b) => a - b);
  fill($('filterShape'), 'shape', shapes, order(Object.keys(shapes)));
}

// 参照顔は初回起動時にサーバーがダウンロードする。その間は進み具合を出し、終わったら一覧を入れ替える。
function faceDownloadText() {
  const download = state.face_download || {};
  if (download.status === 'downloading') {
    return tr('Downloading the face images {percent}%', {percent: Math.round((download.progress || 0) * 100)});
  }
  if (download.status === 'error') return tr('The face images could not be downloaded ({error}). Restart CAMO to try again.', {error: download.error});
  return '';
}

let faceDownloadTimer = null;
function watchFaceDownload() {
  if (faceDownloadTimer || state.face_download?.status !== 'downloading') return;
  faceDownloadTimer = setInterval(async () => {
    try {
      const fresh = await request('/api/faces');
      state.face_download = fresh.face_download;
      state.faces = fresh.faces;
      if ($('faceDialog').open) { fillFilters(); renderFaces(); }
      if (fresh.face_download.status !== 'downloading') { clearInterval(faceDownloadTimer); faceDownloadTimer = null; }
    } catch { /* 次の回にもう一度聞く */ }
  }, 2000);
}

function renderFaces() {
  const filters = {ancestry: $('filterAncestry').value, gender: $('filterGender').value,
                   age: $('filterAge').value, shape: $('filterShape').value};
  const active = Object.values(filters).some(Boolean);
  const shown = state.faces.filter(face => {
    const info = faceInfo(face.name);
    if (!info) return !active;
    return Object.entries(filters).every(([key, value]) => !value || info[key] === value);
  });
  $('faceCount').textContent = [tr('{shown} of {total} faces', {shown: shown.length, total: state.faces.length}),
                                 faceDownloadText()].filter(Boolean).join(' · ');
  $('faceGrid').replaceChildren(...shown.map(face => {
    const button = document.createElement('button');
    button.setAttribute('aria-pressed', String(face.name === faceChoice?.current));
    button.title = faceLabel(face.name);
    const image = document.createElement('img');
    image.loading = 'lazy';
    image.src = face.url;
    image.alt = '';
    const caption = document.createElement('span');
    caption.textContent = faceInfo(face.name) ? face.name.replace(/\.\w+$/, '') : face.name;
    button.append(image, caption);
    button.onclick = () => {
      faceChoice?.done(face.name);
      $('faceDialog').close();
    };
    return button;
  }));
}

function openFaces(current, done) {
  faceChoice = {current, done};
  fillFilters();
  renderFaces();
  $('faceDialog').showModal();
}
for (const id of ['filterAncestry', 'filterGender', 'filterAge', 'filterShape']) $(id).onchange = renderFaces;
$('closeFaces').onclick = () => $('faceDialog').close();
$('addFace').onchange = async () => {
  const file = $('addFace').files[0];
  $('addFace').value = '';
  if (!file) return;
  try {
    const response = await fetch('/api/faces', {method: 'POST', headers: {'X-Filename': encodeURIComponent(file.name)}, body: file});
    const data = await response.json();
    if (!response.ok) throw Error(data.error);
    state.faces = data.faces;
    fillFilters();
    renderFaces();
  } catch (error) {
    $('faceCount').textContent = error.message;
  }
};

// ---- 匿名化 -----------------------------------------------------------------------------------
$('export').onclick = async () => {
  if (!analysis) return;
  const missing = analysis.tracks.filter(track => people[track.track_id].mode === 'face_swap' && !people[track.track_id].face);
  if (missing.length) {
    status('Choose a face for person #{id}.', {id: missing[0].track_id}, true);
    return;
  }
  try {
    status('');
    renderWarnings();
    $('result').hidden = true;
    const {job} = await post('/api/export', {
      id: media.id, tracks: people, device: currentDevice(), audio: audioChoice(), pitch: pitchChoice(),
      fps: media.kind === 'video' ? Number($('exportFps').value) || null : null, line_drawing: $('lineDrawing').checked,
      line_style: $('lineStyle').value, line_background: $('lineBackground').checked,
      swap: {model: settings.swapModel, model_path: settings.swapPath, max_yaw: settings.maxYaw,
             max_pitch: settings.maxPitch, detect_size: settings.detectSize},
    });
    const done = await waitForJob(job);
    const output = done.result;
    showMedia($('resultPreview'), output);
    $('resultPath').textContent = output.path;
    $('download').href = output.url + '?download=1';
    $('download').setAttribute('download', output.name);
    $('result').hidden = false;
    const warnings = [...done.warnings];
    const {not_found: notFound, not_frontal: notFrontal} = output.stats;
    if (notFound) warnings.push(tr('{count} faces to swap were not found and were blacked out.', {count: notFound}));
    if (notFrontal) warnings.push(tr('{count} faces were turned too far to swap and were blacked out.', {count: notFrontal}));
    renderWarnings(warnings);
    const semitones = output.stats.pitch_semitones;
    if (semitones == null) status('Saved.');
    else status('Saved. The voice was shifted by {semitones} semitones.', {semitones: (semitones > 0 ? '+' : '') + semitones});
  } catch (error) {
    status(() => error.message, null, !error.cancelled);
    renderWarnings(error.warnings || []);
  } finally {
    showProgress(null);
    updateBusy();
  }
};

// 音声：含めない（削除）・そのまま・声を匿名化（ピッチを変える）
// 声の高さのスライダーが 0（真ん中）なら声はそのまま、それ以外ならその半音数だけ変える
const audioChoice = () => !$('audioInclude').checked ? 'remove' : Number($('pitchShift').value) ? 'shift' : 'keep';
const pitchChoice = () => audioChoice() === 'shift' ? Number($('pitchShift').value) : null;
const pitchText = value => !value ? tr('Unchanged') : tr('{semitones} semitones', {semitones: (value > 0 ? '+' : '') + value});
$('pitchShift').oninput = () => { $('pitchValue').textContent = pitchText(Number($('pitchShift').value)); };
function fillAudio() {
  $('audioInclude').checked = settings.audio !== 'remove';
  $('pitchShift').value = String(Number(settings.pitch) || 0);
  $('pitchShift').disabled = !$('audioInclude').checked;
  $('pitchValue').textContent = pitchText(Number($('pitchShift').value));
  $('lineDrawing').checked = !!settings.lineDrawing;
  $('lineStyle').value = ['canny', 'teed', 'informative'].includes(settings.lineStyle) ? settings.lineStyle : 'canny';
  $('lineStyle').disabled = !settings.lineDrawing;
  // Canny は常に画面全体を描くので、背景のチェックは学習済みモデルのときだけ使える
  $('lineBackground').checked = !!settings.lineBackground;
  $('lineBackground').disabled = !settings.lineDrawing || $('lineStyle').value === 'canny';
}
for (const id of ['audioInclude', 'pitchShift', 'lineDrawing', 'lineStyle', 'lineBackground']) {
  $(id).onchange = () => {
    settings.audio = audioChoice();
    settings.lineDrawing = $('lineDrawing').checked;
    settings.lineStyle = $('lineStyle').value;
    settings.lineBackground = $('lineBackground').checked;
    settings.pitch = Number($('pitchShift').value);
    saveSettings();
    fillAudio();
  };
}

$('clearCache').onclick = async () => {
  if (!media) return;
  await post('/api/clear-cache', {id: media.id}).catch(() => null);
  media = null;
  analysis = null;
  people = {};
  $('preview').replaceChildren(Object.assign(document.createElement('p'), {className: 'empty',
    textContent: tr('Open a video or image to begin. You can also drop it here.')}));
  $('mediaInfo').textContent = '';
  $('summary').hidden = true;
  renderPeople();
  status('The cache was cleared. The anonymized file was kept.');
  updateBusy();
};

// ---- Settings ---------------------------------------------------------------------------------
const meter = {n: [5, 1], s: [4, 2], m: [3, 3], l: [2, 4], x: [1, 5], custom: [0, 0]};
function paintMeter() {
  const [speed, accuracy] = meter[$('poseModel').value] || [0, 0];
  for (const bar of $('modelMeter').querySelectorAll('.bar')) {
    const value = bar.dataset.kind === 'speed' ? speed : accuracy;
    bar.replaceChildren(...Array.from({length: 5}, (_, index) =>
      Object.assign(document.createElement('i'), {className: index < value ? 'on' : ''})));
  }
}

const currentDevice = () => {
  const values = state.devices.map(device => device.value);
  return values.includes(settings.device) ? settings.device : values[0] || 'cpu';
};

function deviceText(device) {
  if (device.kind === 'cuda' && device.memory_total)
    return tr('{name} — load {usage}%, memory {used}/{total} MiB',
              {name: device.name, usage: Math.round(device.usage), used: Math.round(device.memory_used), total: Math.round(device.memory_total)});
  if (device.kind === 'cpu' && device.usage !== undefined)
    return tr('{name} — load {usage}%, memory {memory}%', {name: device.name, usage: Math.round(device.usage), memory: Math.round(device.memory_percent)});
  return device.name;
}

function fillDevices() {
  const select = $('device');
  select.replaceChildren(...state.devices.map(device => new Option(deviceText(device), device.value)));
  select.value = currentDevice();
  const chosen = state.devices.find(device => device.value === select.value);
  $('deviceLoad').textContent = chosen?.kind === 'cpu'
    ? tr('Without a GPU, expect about a second per frame with face swap.')
    : chosen?.kind === 'mps' ? tr('On Apple silicon, face models run through Core ML and tracking on the GPU.') : '';
}

function fillSettings() {
  fillDevices();
  if (state.custom_pose_model && !$('poseModel').querySelector('option[value=custom]'))
    $('poseModel').add(new Option(tr('Custom: {name}', {name: state.custom_pose_model}), 'custom'));
  $('poseModel').value = settings.poseModel;
  if (!$('poseModel').value) $('poseModel').value = settings.poseModel = 'n';
  $('swapModel').value = settings.swapModel;
  $('swapPath').value = settings.swapPath;
  $('maxYaw').value = settings.maxYaw ?? '';
  $('maxPitch').value = settings.maxPitch ?? '';
  $('detectSize').value = String(settings.detectSize);
  for (const field of trackingFields) $(field).value = String(settings.tracking[field]);
  fillAudio();
  fillMediaOptions();
  paintMeter();
}

function readSettings() {
  settings.device = $('device').value;
  settings.poseModel = $('poseModel').value;
  settings.swapModel = $('swapModel').value;
  settings.swapPath = $('swapPath').value.trim();
  settings.maxYaw = $('maxYaw').value === '' ? '' : Number($('maxYaw').value);  // 空欄は「制限なし」
  settings.maxPitch = $('maxPitch').value === '' ? '' : Number($('maxPitch').value);
  settings.detectSize = Number($('detectSize').value);
  for (const field of trackingFields)
    settings.tracking[field] = field === 'tracker' ? $(field).value : Number($(field).value);
  saveSettings();
  fillDevices();
  paintMeter();
}

for (const element of $('settingsDialog').querySelectorAll('select, input')) element.addEventListener('change', readSettings);
$('openSettings').onclick = () => { fillSettings(); $('settingsDialog').showModal(); };
$('closeSettings').onclick = $('doneSettings').onclick = () => $('settingsDialog').close();
$('resetSettings').onclick = () => {
  const device = settings.device;
  settings = structuredClone(defaults);
  settings.device = device;
  saveSettings();
  fillSettings();
};
$('refreshDevices').onclick = async () => {
  state.devices = await request('/api/devices');
  fillDevices();
};

// ---- Exit, help, language, splitters ----------------------------------------------------------
$('shutdown').onclick = async () => {
  if (!confirm(tr('Stop CAMO?'))) return;
  $('shutdown').disabled = true;
  try {
    await request('/api/shutdown', {method: 'POST'});
    document.body.replaceChildren(Object.assign(document.createElement('p'), {className: 'empty',
      textContent: tr('CAMO stopped. You can close this tab.')}));
  } catch {
    $('shutdown').disabled = false;
  }
};

for (const button of document.querySelectorAll('button.help'))
  button.onclick = () => showHelp($('helpDialog'), button.dataset.help, getLanguage());
$('closeHelp').onclick = () => $('helpDialog').close();

$('language').value = getLanguage();
$('language').onchange = () => {
  setLanguage($('language').value);
  $('status').textContent = statusMessage();
  if (!$('progressRow').hidden) $('progressText').textContent = progressMessage();
  if (media) $('mediaInfo').textContent = tr('{name} · results are saved in {folder}', {name: media.name, folder: media.output_dir});
  renderPeople();
  renderSummary();
  fillSettings();
  if ($('faceDialog').open) { fillFilters(); renderFaces(); }
};

for (const splitter of document.querySelectorAll('.splitter')) {
  const name = splitter.dataset.split;
  const variable = name === 'left' ? '--left-width' : '--top-height';
  const saved = localStorage.getItem('camo-split-' + name);
  if (saved) $('workbench').style.setProperty(variable, saved);
  splitter.onpointerdown = event => {
    event.preventDefault();
    splitter.setPointerCapture(event.pointerId);
    splitter.classList.add('dragging');
    document.body.classList.add('resizing');
    const box = splitter.parentElement.getBoundingClientRect();  // 左右は上段の中、上下は画面全体の中で測る
    splitter.onpointermove = move => {
      const ratio = name === 'left' ? (move.clientX - box.left) / box.width : (move.clientY - box.top) / box.height;
      const value = `${Math.round(Math.min(.8, Math.max(.2, ratio)) * 1000) / 10}%`;
      $('workbench').style.setProperty(variable, value);
      localStorage.setItem('camo-split-' + name, value);
    };
    splitter.onpointerup = () => {
      splitter.onpointermove = null;
      splitter.classList.remove('dragging');
      document.body.classList.remove('resizing');
    };
  };
  splitter.ondblclick = () => {
    $('workbench').style.removeProperty(variable);
    localStorage.removeItem('camo-split-' + name);
  };
}

// ---- Start ------------------------------------------------------------------------------------
setLanguage(getLanguage());
state = await request('/api/state');
fillSettings();
updateBusy();
if (!state.faces.length && state.face_download?.status !== 'downloading') {
  status('No face images were found. Add some in Choose a face, or put them in {folder}.', {folder: state.faces_dir});
}
watchFaceDownload();
