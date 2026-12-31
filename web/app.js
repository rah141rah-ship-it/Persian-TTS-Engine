if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("./sw.js").catch((error) => {
      console.warn("Service worker registration failed:", error);
    });
  });
}
const worker = new Worker("./worker.js");
const $ = (id) => document.getElementById(id);
let ready = false, busy = false, lastAudio = null, lastSampleRate = 24000, currentId = 0, audioUrl = null;
let streamContext = null, streamNextTime = 0, streamSources = [];

function status(message){ $("status").textContent = message; }
function setBusy(value){
  busy = value;
  $("speak").disabled = value;
  $("stop").disabled = !value;
}
function wavBlob(samples, sampleRate){
  const buffer = new ArrayBuffer(44 + samples.length * 2), view = new DataView(buffer);
  const write = (o, s) => { for(let i = 0; i < s.length; i++) view.setUint8(o + i, s.charCodeAt(i)); };
  write(0, "RIFF"); view.setUint32(4, 36 + samples.length * 2, true); write(8, "WAVE"); write(12, "fmt ");
  view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true); view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true); view.setUint16(34, 16, true); write(36, "data"); view.setUint32(40, samples.length * 2, true);
  let offset = 44;
  for(let i = 0; i < samples.length; i++){
    const sample = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(offset, sample < 0 ? sample * 32768 : sample * 32767, true);
    offset += 2;
  }
  return new Blob([buffer], {type:"audio/wav"});
}
function play(samples, rate){
  const player = $("player");
  if(audioUrl) URL.revokeObjectURL(audioUrl);
  audioUrl = URL.createObjectURL(wavBlob(samples, rate));
  player.src = audioUrl;
  player.hidden = false;
  player.load();
  const attempt = player.play();
  if(attempt && typeof attempt.catch === "function"){
    attempt.catch(() => status("صدا تولید شد. برای پخش، دکمهٔ پخشِ پایین را لمس کنید."));
  }
}
worker.onmessage = (event) => {
  const m = event.data;
  if(m.id != null && m.id !== currentId) return;
  if(m.type === "status"){
    status(m.text || "در حال آماده‌سازی…");
    if(m.progress != null) $("progress").value = m.progress;
  }
  if(m.type === "ready"){
    ready = true;
    status("مدل‌ها آماده‌اند. در حال تولید گفتار…");
  }
  if(m.type === "chunk"){
    status("در حال خواندن؛ بخش " + (m.index + 1) + " از " + m.total + "…");
    if(streamContext && m.audio && m.audio.length){
      const buffer = streamContext.createBuffer(1, m.audio.length, m.sampleRate || 24000);
      buffer.copyToChannel(m.audio, 0);
      const source = streamContext.createBufferSource();
      source.buffer = buffer;
      source.connect(streamContext.destination);
      const startAt = Math.max(streamNextTime, streamContext.currentTime + 0.04);
      source.start(startAt);
      streamNextTime = startAt + buffer.duration;
      streamSources.push(source);
      source.onended = () => { streamSources = streamSources.filter(item => item !== source); };
    }
  }
  if(m.type === "done"){
    lastAudio = m.audio;
    lastSampleRate = m.sampleRate || 24000;
    if(!streamContext) play(lastAudio, lastSampleRate);
    $("save").disabled = false;
    setBusy(false);
    $("progress").value = 1;
    const s = m.stats || {};
    const audioSec = Number(s.audioSec || 0);
    const processingSec = Number(s.totalSec || 0);
    const factor = processingSec > 0 ? audioSec / processingSec : 0;
    const firstSec = Number(s.ttfbSec || 0);
    status(
      "تولید انجام شد. زمان پردازش: " + processingSec.toFixed(1) +
      " ثانیه؛ مدت صدا: " + audioSec.toFixed(1) +
      " ثانیه؛ شروع نخستین صدا: " + firstSec.toFixed(1) +
      " ثانیه؛ سرعت نسبی: " + factor.toFixed(2) +
      " برابر زمان واقعی. فایل WAV آمادهٔ پخش و ذخیره است."
    );
  }
  if(m.type === "error"){
    setBusy(false);
    status("خطا: " + m.message);
  }
};
worker.onerror = (event) => {
  setBusy(false);
  status("خطای اجرای موتور گفتار: " + (event.message || "بارگذاری Worker ناموفق بود."));
};
$("speak").addEventListener("click", () => {
  const text = $("text").value.trim();
  if(!text){ status("ابتدا متن فارسی را وارد کنید."); return; }
  currentId++;
  lastAudio = null;
  $("save").disabled = true;
  $("player").pause();
  $("player").hidden = true;
  setBusy(true);
  $("progress").value = 0;
  status("در حال آماده‌سازی مدل‌ها و تولید نخستین بخش…");
  try{
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if(AudioContextClass){
      if(streamContext) streamContext.close().catch(() => {});
      streamContext = new AudioContextClass({sampleRate:24000});
      streamNextTime = streamContext.currentTime + 0.12;
      streamSources = [];
      streamContext.resume().catch(() => {});
    }
  }catch(error){ streamContext = null; }
  worker.postMessage({
    type:"speak", id:currentId, text, voice:$("voice").value,
    speed:Number($("speed").value), pitchShift:0, pitchRange:1.05
  });
});
$("stop").addEventListener("click", () => {
  worker.postMessage({type:"cancel", id:currentId});
  streamSources.forEach(source => { try{ source.stop(); }catch(error){} });
  streamSources = [];
  $("player").pause();
  setBusy(false);
  status("درخواست توقف ارسال شد.");
});
$("save").addEventListener("click", () => {
  if(!lastAudio) return;
  const blob = wavBlob(lastAudio, lastSampleRate);
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "persian-tts.wav";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1500);
});
window.addEventListener("beforeunload", () => {
  if(audioUrl) URL.revokeObjectURL(audioUrl);
});
