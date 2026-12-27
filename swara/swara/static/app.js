// Thin client: speak, play notes, record, send to Python. No lesson logic here.
// Turns are half-duplex: the mic is never open while Swara is making sound,
// otherwise she hears herself and marks her own notes.
const $ = id => document.getElementById(id);
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let ctx, mic, state, lang, recogniser = null, busy = false, over = false;

const status = text => { $("status").textContent = text; };
const log = (text, who) => {
  const p = document.createElement("p");
  p.textContent = text;
  p.className = who || "";
  $("log").prepend(p);
};
const sleep = ms => new Promise(r => setTimeout(r, ms));

function speak(text) {
  return new Promise(resolve => {
    if (!window.speechSynthesis) return resolve();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "en-IN";
    u.rate = 0.95;
    // Some browsers never fire onend; never let the lesson freeze on that.
    const guard = setTimeout(resolve, 2000 + text.length * 90);
    u.onend = u.onerror = () => { clearTimeout(guard); resolve(); };
    speechSynthesis.cancel();
    speechSynthesis.speak(u);
  });
}

async function tone(hz, seconds) {
  const t = ctx.currentTime, gain = ctx.createGain();
  gain.gain.setValueAtTime(0, t);
  gain.gain.linearRampToValueAtTime(0.25, t + 0.05);
  gain.gain.setValueAtTime(0.25, t + seconds - 0.1);
  gain.gain.linearRampToValueAtTime(0, t + seconds);
  gain.connect(ctx.destination);
  for (const [mult, type] of [[1, "triangle"], [2, "sine"]]) {
    const osc = ctx.createOscillator(), level = ctx.createGain();
    osc.type = type;
    osc.frequency.value = hz * mult;
    level.gain.value = mult === 1 ? 1 : 0.3;
    osc.connect(level).connect(gain);
    osc.start(t);
    osc.stop(t + seconds);
  }
  await sleep(seconds * 1000);
}

// Record until 1.5 s of quiet after singing, or until maxSeconds.
async function record(maxSeconds) {
  // Noise suppression treats a held note as noise and removes it, so turn it off.
  mic = await navigator.mediaDevices.getUserMedia({
    audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } });
  const source = ctx.createMediaStreamSource(mic);
  const node = ctx.createScriptProcessor(4096, 1, 1); // old API, but 3 lines vs a worklet file
  const chunks = [];
  let heard = false, quiet = 0, total = 0;
  await new Promise(resolve => {
    node.onaudioprocess = e => {
      const data = new Float32Array(e.inputBuffer.getChannelData(0));
      chunks.push(data);
      const seconds = data.length / ctx.sampleRate;
      const rms = Math.sqrt(data.reduce((s, x) => s + x * x, 0) / data.length);
      total += seconds;
      if (rms > 0.01) { heard = true; quiet = 0; } else quiet += seconds;
      if (total >= maxSeconds || (heard && quiet > 1.5)) resolve();
    };
    source.connect(node);
    node.connect(ctx.destination);
  });
  node.onaudioprocess = null;
  source.disconnect();
  node.disconnect();
  mic.getTracks().forEach(t => t.stop());
  return toInt16(chunks, ctx.sampleRate);
}

// Downsample to 16 kHz by averaging, and pack as 16-bit integers.
function toInt16(chunks, rate) {
  const all = new Float32Array(chunks.reduce((n, c) => n + c.length, 0));
  let at = 0;
  for (const c of chunks) { all.set(c, at); at += c.length; }
  const step = rate / 16000, out = new Int16Array(Math.floor(all.length / step));
  for (let i = 0; i < out.length; i++) {
    const a = Math.floor(i * step), b = Math.floor((i + 1) * step);
    let sum = 0;
    for (let j = a; j < b; j++) sum += all[j];
    out[i] = Math.max(-1, Math.min(1, sum / (b - a))) * 32767;
  }
  return out;
}

async function api(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error("server said " + res.status);
  return res.json();
}

function stopListening() {
  if (!recogniser) return;
  const r = recogniser;
  recogniser = null;
  r.onend = r.onresult = r.onerror = null;
  r.abort();
}

function listenForSpeech() {
  if (over) return;
  if (!Recognition) return status("Your turn: tap a button or type. (Voice commands need Chrome.)");
  stopListening();
  const r = recogniser = new Recognition();
  r.lang = "en-IN";
  r.onresult = e => heard(e.results[0][0].transcript);
  r.onerror = e => {
    if (["not-allowed", "network", "service-not-allowed", "audio-capture"].includes(e.error)) {
      recogniser = null;
      status("Voice commands unavailable (" + e.error + "). Use the buttons.");
    }
  };
  // Recognition stops by itself after silence; restart while it is still our turn.
  r.onend = () => { if (recogniser === r) setTimeout(() => recogniser === r && r.start(), 300); };
  r.start();
  status("Your turn: speak (again, next, one note, stop) or ask a question.");
}

function showRaga({ raga, part }) {
  $("ragaBox").hidden = false;
  $("raga").value = raga.name;
  $("ragaName").textContent = raga.name + " · now: " + (part === "both" ? "both ways" : part);
  $("aro").textContent = "Arohanam: " + raga.arohanam.join(" ");
  $("ava").textContent = "Avarohanam: " + raga.avarohanam.join(" ");
  $("gamaka").hidden = !raga.gamaka;
  // Links are searches, not specific videos, so they cannot go dead or be made up.
  $("songs").replaceChildren(...raga.songs.map(song => {
    const li = document.createElement("li"), a = document.createElement("a");
    a.textContent = song.title;
    a.target = "_blank";
    a.rel = "noopener";
    a.href = "https://www.youtube.com/results?search_query=" +
      encodeURIComponent(`${song.title} ${song.composer} ${raga.name} carnatic`);
    li.append(a, " · " + song.composer + (song.checked ? "" : " (please check raga)"));
    return li;
  }));
}

function showMarks(marks) {
  $("marks").replaceChildren(...marks.map(m => {
    const s = document.createElement("span");
    s.className = m.verdict;
    s.textContent = `${m.name} ${m.verdict === "ok" ? "✓" : m.verdict === "high" ? "↑" : "↓"} ${m.cents}`;
    return s;
  }));
}

// Carry out one reply from the server, then decide whose turn it is.
async function run(reply) {
  state = reply.state;
  showRaga(reply);
  if (reply.marks) showMarks(reply.marks);
  log(reply.say);
  status("Swara is speaking…");
  await speak(reply.say);
  if (reply.card) {
    over = true;
    $("cardText").textContent = reply.card;
    $("share").href = "https://wa.me/?text=" + encodeURIComponent(reply.card);
    $("card").hidden = false;
    $("setup").hidden = false;
    $("lesson").hidden = true;
    return status("Lesson over.");
  }
  if (reply.play.length) {
    status("Listen: " + reply.target);
    for (const hz of reply.play) await tone(hz, reply.beat);
  }
  if (!reply.listen) return;
  await sleep(300);
  await tone(1200, 0.15);
  await sleep(150);
  status(reply.listen === "sa" ? "🎤 Sing one long aaa now" : "🎤 Sing now: " + reply.target);
  const seconds = reply.listen === "sa" ? 5 : Math.min(45, 4 + reply.play.length * reply.beat * 1.8);
  const audio = await record(seconds);
  status("Checking your notes…");
  const next = await api("/api/sing?mode=" + reply.listen, {
    method: "POST", headers: { "x-state": JSON.stringify(state) }, body: audio });
  await run(next);
}

async function turn(getReply) {
  if (busy) return;
  busy = true;
  setButtons();
  stopListening();
  try {
    await run(await getReply());
  } catch (err) {
    console.error(err);
    log("Something went wrong: " + err.message);
  }
  busy = false;
  setButtons();
  listenForSpeech();
}

// Greyed-out buttons show that it is not the student's turn yet.
function setButtons() {
  $("raga").disabled = busy;
  document.querySelectorAll("#lesson button").forEach(b => { b.disabled = busy; });
}

function heard(text) {
  if (busy) return;
  log(text, "you");
  turn(() => api("/api/speech", {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ state, text }) }));
}

$("start").onclick = () => {
  ctx = ctx || new AudioContext();
  ctx.resume();
  lang = $("lang").value;
  over = false;
  $("setup").hidden = true;
  $("card").hidden = true;
  $("lesson").hidden = false;
  $("marks").replaceChildren();
  turn(() => api(`/api/start?lang=${lang}&raga=${encodeURIComponent($("raga").value)}`));
};
api("/api/ragas").then(names => $("raga").replaceChildren(...names.map(n => new Option(n))));
// Choosing from the list works like saying the raga's name.
$("raga").onchange = () => { if (state && !over) heard($("raga").value); };
document.querySelectorAll("[data-cmd]").forEach(b => b.onclick = () => heard(b.dataset.cmd));
$("form").onsubmit = e => {
  e.preventDefault();
  const text = $("typed").value.trim();
  if (text && !busy) { $("typed").value = ""; heard(text); }
};
