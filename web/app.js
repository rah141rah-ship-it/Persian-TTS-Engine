const worker = new Worker("./worker.js");
const $ = (id) => document.getElementById(id);
let ready = false, busy = false, lastAudio = null, currentId = 0, audioUrl = null;
function status(message){ $("status").textContent = message; }
function setBusy(value){ busy=value; $("speak").disabled=value; $("stop").disabled=!value; }
function wavBlob(samples, sampleRate){
  const buffer=new ArrayBuffer(44+samples.length*2), view=new DataView(buffer);
  const write=(o,s)=>{for(let i=0;i<s.length;i++)view.setUint8(o+i,s.charCodeAt(i));};
  write(0,"RIFF");view.setUint32(4,36+samples.length*2,true);write(8,"WAVE");write(12,"fmt ");
  view.setUint32(16,16,true);view.setUint16(20,1,true);view.setUint16(22,1,true);
  view.setUint32(24,sampleRate,true);view.setUint32(28,sampleRate*2,true);
  view.setUint16(32,2,true);view.setUint16(34,16,true);write(36,"data");view.setUint32(40,samples.length*2,true);
  let offset=44;for(let i=0;i<samples.length;i++){const s=Math.max(-1,Math.min(1,samples[i]));view.setInt16(offset,s<0?s*32768:s*32767,true);offset+=2;}
  return new Blob([buffer],{type:"audio/wav"});
}
function play(samples, rate){
  const ctx=new (window.AudioContext||window.webkitAudioContext)({sampleRate:rate});
  const audio=ctx.createBuffer(1,samples.length,rate);audio.copyToChannel(samples,0);
  const src=ctx.createBufferSource();src.buffer=audio;src.connect(ctx.destination);src.start();
  $("player").hidden=false;
  if(audioUrl)URL.revokeObjectURL(audioUrl);
  audioUrl=URL.createObjectURL(wavBlob(samples,rate));$("player").src=audioUrl;
}
worker.onmessage=(event)=>{
 const m=event.data;
 if(m.type==="status"){status(m.text||"در حال آماده‌سازی…");if(m.progress!=null)$("progress").value=m.progress;}
 if(m.type==="ready"){ready=true;status("مدل‌ها آماده‌اند. در حال تولید گفتار…");}
 if(m.type==="chunk"){status("در حال تولید بخش "+(m.index+1)+" از "+m.total+"…");}
 if(m.type==="done"){
   lastAudio=m.audio;play(m.audio,m.sampleRate);$("save").disabled=false;
   setBusy(false);$("progress").value=1;status("تولید صدا انجام شد. می‌توانید پخش یا فایل WAV را ذخیره کنید.");
 }
 if(m.type==="error"){setBusy(false);status("خطا: "+m.message);}
};
$("speak").addEventListener("click",()=>{
 const text=$("text").value.trim();if(!text){status("ابتدا متن فارسی را وارد کنید.");return;}
 currentId++;lastAudio=null;$("save").disabled=true;setBusy(true);$("progress").value=0;
 status("در حال بارگذاری مدل‌ها؛ دریافت اولیه ممکن است چند دقیقه طول بکشد…");
 worker.postMessage({type:"speak",id:currentId,text,voice:$("voice").value,speed:Number($("speed").value),pitchShift:0,pitchRange:1.05});
});
$("stop").addEventListener("click",()=>{worker.postMessage({type:"cancel",id:currentId});setBusy(false);status("درخواست توقف ارسال شد.");});
$("save").addEventListener("click",()=>{
 if(!lastAudio)return;const blob=wavBlob(lastAudio,24000),url=URL.createObjectURL(blob),a=document.createElement("a");
 a.href=url;a.download="persian-tts.wav";a.click();setTimeout(()=>URL.revokeObjectURL(url),1500);
});
