"use strict";

// Channel recordings for offline audio comparison (Aircraft Voice only). Display
// only: nothing here sends a receiver command. Recording never retunes, changes a
// setting, pauses audio or extends the listening timer.
const recordSize=bytes=>!bytes?'0 MB':bytes>=1048576?(bytes/1048576).toFixed(1)+' MB':Math.max(1,Math.round(bytes/1024))+' kB';
const recordSeconds=value=>Math.round(Number(value)||0)+' s';

// Returns '' when a recording can start, 'running' while one runs, else the reason it cannot.
function recordBlocked(receiver,pageId,controllerId) {
  const active=['receiving','scanning','holding'].includes(receiver.state);
  if(!active)return 'Start reception on one aircraft frequency first.';
  if(receiver.task!==pageId)return 'Another section is using the receiver. Start reception here first.';
  if(receiver.gain_sweep?.state==='running')return 'Wait for the gain measurement to finish.';
  if(receiver.scan||receiver.state!=='receiving')return 'Stop the scan and listen on one frequency first; scans cannot be recorded.';
  if(receiver.owner_client_id!==controllerId)return 'Another browser controls the receiver. Use Take control & apply settings first.';
  if(receiver.recording?.state==='running')return 'running';
  const library=receiver.recordings;
  if(!library)return 'This receiver version cannot record.';
  if(library.limit_bytes-library.bytes<90*48000*8)return 'Recording storage is full. Saved recordings must be collected and removed first.';
  return '';
}

function renderRecording(receiver,pageId,controllerId) {
  const panel=document.querySelector('.record-panel');if(!panel)return;
  const q=selector=>panel.querySelector(selector);
  const blocked=recordBlocked(receiver,pageId,controllerId),recording=receiver.recording,library=receiver.recordings;
  const held=library?recordSeconds(library.lookback_seconds):'0 s';
  let state=blocked;
  if(blocked==='running')state='Recording '+(recording.frequency_hz/1e6).toFixed(3)+' MHz · '+recordSeconds(recording.seconds_before)+' before the button · '+recordSeconds(recording.seconds_after)+' of '+recordSeconds(recording.seconds_after_target)+' after. Listening continues. Stop receiver, a retune or Apply ends it and keeps what was captured.';
  else if(!blocked)state='Ready · the last '+held+' on '+(receiver.frequency_hz/1e6).toFixed(3)+' MHz are held in memory and would be saved with the recording.';
  q('[data-record-state]').textContent=state;
  let last='';
  if(recording&&recording.state!=='running'){
    const words={saved:'Saved',interrupted:'Saved, ended early',failed:'Not saved'}[recording.state]||recording.state;
    last=words+' '+new Date(recording.ended_at*1000).toLocaleTimeString()+(recording.state==='failed'?'':' · '+recordSeconds(recording.seconds)+' ('+recordSeconds(recording.seconds_before)+' before, '+recordSeconds(recording.seconds_after)+' after) · '+recordSize(recording.bytes))+' · '+recording.reason;
  }
  q('[data-record-last]').textContent=last||(library?.error||'');
  q('[data-record-storage]').textContent=library?library.count+' saved · '+recordSize(library.bytes)+' of '+recordSize(library.limit_bytes)+' used':'Recording storage is not reported.';
  const body=q('[data-record-rows]'),recent=library?.recent||[];
  const key=recent.map(clip=>clip.name).join('|');
  if(body.dataset.key===key&&body.children.length)return;
  body.dataset.key=key;body.replaceChildren();
  for(const clip of recent){
    const row=document.createElement('tr');
    const values=[clip.at?new Date(clip.at*1000).toLocaleString():'—',clip.frequency_hz?(clip.frequency_hz/1e6).toFixed(3):'—',recordSeconds(clip.seconds)+(clip.end==='complete'?'':' · ended early'),recordSize(clip.bytes),clip.note||'—'];
    for(const value of values){const cell=document.createElement('td');cell.textContent=value;row.append(cell);}
    body.append(row);
  }
  if(!recent.length){const row=document.createElement('tr'),cell=document.createElement('td');cell.colSpan=5;cell.textContent='No recordings saved.';row.append(cell);body.append(row);}
}
