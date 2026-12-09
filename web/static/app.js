"use strict";
const $ = (s, root=document) => root.querySelector(s);
const $$ = (s, root=document) => [...root.querySelectorAll(s)];
const csrf = $('meta[name="csrf-token"]').content;
let selectedHz=0, pageRequest, lastState, lastStateAt=0, toastTimer, socket, pollTimer;
const audio=$('#audio');

function toast(message) {
  const el=$('#toast'); el.textContent=message; el.hidden=false;
  clearTimeout(toastTimer); toastTimer=setTimeout(()=>{el.hidden=true;},5000);
}
async function api(path, options={}) {
  const response=await fetch('/api/v1/'+path, {...options, headers:{'Content-Type':'application/json','X-CSRF-Token':csrf,...options.headers}});
  if(response.status===401){ location.assign('/login'); throw new Error('Session expired'); }
  const data=await response.json();
  if(!response.ok) throw new Error(typeof data.detail==='string'?data.detail:'Check the entered values.');
  return data;
}
function page(){return $('.page');}
function units(){return page().dataset.page==='am-radio'?1000:1000000;}
function selectFrequency(hz, label, purpose, mode) {
  const p=page(); if(!Number.isSafeInteger(hz)||hz<Number(p.dataset.low)||hz>Number(p.dataset.high)){toast('Enter a frequency within this reference band.'); return;}
  selectedHz=hz;
  $('#frequency-input').value=String(hz/units());
  $('#frequency-display').textContent=(hz/units()).toFixed(units()===1000?0:(p.dataset.page==='ham-hf'?6:3));
  $('#channel-label').textContent=label||'Selected frequency';
  $('#channel-purpose').textContent=purpose||'Saved selection only · receiver not tuned';
  if(mode&&$('#mode-select')) $('#mode-select').value=mode;
  if($('#selected-mode')) $('#selected-mode').textContent=$('#mode-select').value;
  $$('.channel-row').forEach(row=>row.classList.toggle('active',Number(row.dataset.hz)===hz));
}
function setupPage() {
  const p=page();
  if(p.dataset.mode) selectFrequency(Number(p.dataset.initial), $('#channel-label').textContent, $('#channel-purpose').textContent);
  if($('#secure-context')) $('#secure-context').textContent=window.isSecureContext?'Available':'Not available';
  if($('#worklet-support')) $('#worklet-support').textContent=('AudioWorkletNode' in window)?'Detected; untested':'Not available';
  if(typeof setupVHF==='function')setupVHF();
  if(lastState) renderState(lastState,false);
}
async function navigate(url, push=true) {
  if(pageRequest) pageRequest.abort();
  pageRequest=new AbortController();
  try {
    const response=await fetch(url,{headers:{'X-SDR-Fragment':'1'},signal:pageRequest.signal});
    if(response.redirected&&new URL(response.url).pathname==='/login'){location.assign('/login');return;}
    if(!response.ok) throw new Error('Unable to open this section.');
    const markup=await response.text();
    $('#workspace').innerHTML=markup;
    if(push) history.pushState({},'',url);
    const id=page().dataset.page;
    $$('.band-tile').forEach(el=>{el.classList.toggle('selected',el.dataset.module===id);if(el.dataset.module===id)el.setAttribute('aria-current','page');else el.removeAttribute('aria-current');});
    document.title=$('h1').textContent.trim()+' · TRAVBOAT SDR';
    setupPage();
    $('#workspace').focus({preventScroll:true});
    window.scrollTo({top:0,behavior:'instant'});
  } catch(error) {if(error.name!=='AbortError')toast(error.message);}
}
function duration(seconds) {
  if(!Number.isFinite(seconds))return 'Unavailable';
  const days=Math.floor(seconds/86400), hours=Math.floor(seconds%86400/3600), minutes=Math.floor(seconds%3600/60);
  return (days?days+'d ':'')+hours+'h '+minutes+'m';
}
function setText(id,value){const el=$('#'+id);if(el)el.textContent=value??'Unavailable';}
function renderReceiver(state) {
  if(!$('#receiver-tuner'))return;
  const r=state.receiver, id=r.identity, host=state.inventory_stale?{}:(state.inventory?.host||{});
  const usb=state.inventory_stale?null:state.inventory?.usb?.[0];
  const labels={idle:'Connected · idle',starting:'Starting',absent:'Receiver disconnected',busy:'Receiver busy',permission_denied:'USB permission denied',ambiguous:'Ambiguous USB identity',error:'Receiver error',stopped:'Receiver stopped',backend_stale:'Receiver status stale',backend_unavailable:'Receiver service unavailable',not_configured:'Receiver not configured'};
  const title=(r.state==='scanning'&&r.gain_sweep?.state==='running'?'Connected · measuring gain steps':{receiving:'Connected · receiving',scanning:'Connected · scanning',holding:'Connected · holding'}[r.state])||labels[r.state]||'Receiver unavailable';
  const opened=['idle','receiving','scanning','holding'].includes(r.state);
  setText('usb-state',title);setText('usb-detail',r.reason);
  setText('receiver-badge',title);$('#receiver-badge').classList.toggle('positive',opened);
  setText('receiver-product',id?[id.manufacturer,id.product].join(' · '):usb?.product);
  setText('receiver-serial',id?.serial);setText('receiver-tuner',id?.tuner);
  setText('receiver-usb',usb?'USB '+usb.speed_mbps+' Mbit/s · port '+usb.usb_port:'No fresh USB observation');
  setText('receiver-driver',usb?(usb.driver==='usbfs'?'Userspace USB · usbfs':usb.driver||'Released for userspace SDR'):'Unknown');
  setText('receiver-access',opened?'Open in receiver service':r.access?.reason||r.reason);
  setText('receiver-sampling',id?.sampling_mode);
  const gains=id?.gain_steps_db||[];
  setText('receiver-gains',gains.length?gains[0].toFixed(1)+' to '+gains.at(-1).toFixed(1)+' dB · '+gains.length+' steps':'Unavailable');
  setText('receiver-clocks',id?(id.rtl_clock_hz/1e6).toFixed(1)+' / '+(id.tuner_clock_hz/1e6).toFixed(1)+' MHz':'Unavailable');
  setText('receiver-ppm',id?id.frequency_correction_ppm+' ppm (configured)':'Unavailable');
  setText('receiver-bias',id?'Off requested · software locked off':'Unknown');
  setText('receiver-task',r.state==='idle'?'Idle · no acquisition':r.task||'No active acquisition');
  setText('receiver-owner',opened?(r.owner?'Receiver service · '+r.owner:'Dedicated receiver service'):'Not confirmed');
  setText('receiver-frequency',r.frequency_hz?r.frequency_hz+' Hz':'Not tuned');
  setText('receiver-rate',id?.configured_sample_rate_hz?id.configured_sample_rate_hz+' samples/s':'Not configured');
  setText('receiver-loss',r.acquisition_enabled?(r.queue_dropped_samples||0)+' software queue drops · USB loss unmeasured':'Not measured · acquisition idle');
  setText('receiver-uptime',duration(r.uptime_seconds));
  setText('receiver-age',r.observation_age_seconds===null?'No observation':r.observation_age_seconds+' seconds');
  setText('receiver-reason',r.reason+(r.access_stale?' Host access observation is stale.':''));
  setText('receiver-version',r.backend_version?'v'+r.backend_version:'Unavailable');
  setText('receiver-library',r.driver_revision?'RTL-SDR Blog · '+r.driver_revision.slice(0,12)+' · bias-tee-off patch':'Unavailable');
  setText('receiver-opens',r.open_attempts??'Unavailable');
  setText('host-identity',host.hostname?host.hostname+' / '+host.architecture:'Unavailable');
  setText('host-uptime',duration(host.uptime_seconds));
  setText('host-memory',host.memory_total_bytes?(host.memory_available_bytes/1073741824).toFixed(1)+' / '+(host.memory_total_bytes/1073741824).toFixed(1)+' GiB':'Unavailable');
  setText('host-load',host.load_average?host.load_average.map(v=>v.toFixed(2)).join(' / ')+' · '+host.cpu_count+' CPUs':'Unavailable');
  setText('host-temperature',Number.isFinite(host.temperature_c)?host.temperature_c.toFixed(1)+' °C · '+host.temperature_sensor:'Unavailable');
  setText('host-kernel',host.kernel);
}
function renderState(state, received=true) {
  if(received){
    lastState=state;
    lastStateAt=performance.now();
    const conn=$('#connection-state'); conn.textContent='Connected';conn.classList.add('online');
  }
  if($('#uptime')) $('#uptime').textContent=duration(state.uptime_seconds);
  if($('#usb-state')) {
    const items=state.inventory?.usb||[];
    $('#usb-state').textContent=state.inventory_stale?'USB status unavailable':items.length?'USB receiver detected':'No RTL USB device found';
    $('#usb-detail').textContent=state.inventory_stale?'No fresh host observation. Reception is not enabled.':items.length?(items[0].driver||'No kernel driver')+' · reception not enabled':'Connect the receiver to BOATPI5. No RF task is running.';
    $('#inventory-age').textContent=state.inventory_age_seconds===null?'No observation':Math.round(state.inventory_age_seconds)+' seconds'+(state.inventory_stale?' · stale':'');
  }
  renderReceiver(state);
  if(typeof renderVHF==='function')renderVHF(state);
  $('#audio-play').disabled=!state.audio_test_available;
  if(!received)ageStatus();
}
function ageStatus(){
  if(!lastState)return;
  const elapsed=(performance.now()-lastStateAt)/1000;
  const state={...lastState,receiver:{...lastState.receiver}};
  if(state.receiver.observation_age_seconds!==null)state.receiver.observation_age_seconds=Math.round((state.receiver.observation_age_seconds+elapsed)*10)/10;
  if(elapsed>12){
    Object.assign(state.receiver,{state:'backend_stale',identity:null,task:null,frequency_hz:null,mode:null,metrics:null,scan:null,owner:null,owner_client_id:null,acquisition_enabled:false,reason:'No recent website update. Current receiver readiness is unknown.'});
    $('#connection-state').textContent='Disconnected';$('#connection-state').classList.remove('online');
  }
  if(elapsed+(state.inventory_age_seconds||0)>90)state.inventory_stale=true;
  renderReceiver(state);
  if(typeof renderVHF==='function')renderVHF(state);
}
async function refreshState(){try{renderState(await api('state'));}catch(error){$('#connection-state').textContent='Disconnected';$('#connection-state').classList.remove('online');}}
function connectEvents(){
  const scheme=location.protocol==='https:'?'wss:':'ws:';
  socket=new WebSocket(scheme+'//'+location.host+'/api/v1/events');
  socket.onmessage=event=>{try{const message=JSON.parse(event.data);if(message.type==='snapshot')renderState(message.state);}catch{/* Next snapshot repairs the view. */}};
  socket.onclose=()=>{$('#connection-state').textContent='Disconnected';$('#connection-state').classList.remove('online');pollTimer=setTimeout(()=>{refreshState();connectEvents();},5000);};
  socket.onerror=()=>socket.close();
}
async function refreshPresets(){
  const rows=await api('presets?module='+encodeURIComponent(page().dataset.page));
  const target=$('#preset-list'); if(!target)return;
  target.replaceChildren();
  if(!rows.length){const empty=document.createElement('p');empty.className='small muted';empty.textContent='No saved presets for this band.';target.append(empty);}
  for(const row of rows){
    const wrap=document.createElement('div');wrap.className='preset-row';
    const load=document.createElement('button');load.className='preset-load';load.dataset.hz=row.frequency_hz;load.dataset.label=row.name;load.dataset.mode=row.mode;load.textContent=row.name;
    const detail=document.createElement('small');detail.textContent=row.frequency_hz+' Hz · '+row.mode;load.append(detail);
    const remove=document.createElement('button');remove.className='preset-delete subtle';remove.dataset.id=row.id;remove.setAttribute('aria-label','Delete preset '+row.name);remove.textContent='×';
    wrap.append(load,remove);target.append(wrap);
  }
}
document.addEventListener('click',async event=>{
  const link=event.target.closest('a[data-nav]');
  if(link&&!event.metaKey&&!event.ctrlKey&&!event.shiftKey&&event.button===0){event.preventDefault();navigate(link.getAttribute('href'));return;}
  const button=event.target.closest('button');if(!button||button.disabled)return;
  try {
    if(button.dataset.hz) selectFrequency(Number(button.dataset.hz),button.dataset.label,button.dataset.purpose,button.dataset.mode);
    if(button.dataset.step)selectFrequency(selectedHz+Number(button.dataset.step)*Number(page().dataset.step));
    if(button.id==='select-frequency')selectFrequency(Math.round(Number($('#frequency-input').value)*units()));
    if(button.id==='favorite-focus')$('#preset-name').focus();
    if(button.classList.contains('preset-delete')){await api('presets/'+button.dataset.id,{method:'DELETE'});await refreshPresets();toast('Preset deleted.');}
    if(button.id==='refresh-status'){await refreshState();toast('Status refreshed.');}
    if(button.id==='settings-open')$('#settings-dialog').showModal();
    if(button.id==='settings-close')$('#settings-dialog').close();
    if(button.id==='logout'){await api('logout',{method:'POST'});audio.pause();location.assign('/login');}
    if(button.dataset.view){
      $$('.tab-list [role=tab]').forEach(tab=>tab.setAttribute('aria-selected',String(tab===button)));
      $$('[data-view-panel]').forEach(panel=>{panel.hidden=panel.dataset.viewPanel!==button.dataset.view;});
    }
    if(button.id==='audio-play'){
      const diagnostic=audio.getAttribute('src')?.includes('diagnostic.mp3');
      if(diagnostic&&!audio.paused){audio.pause();return;}
      if(typeof localAudioStop==='function')localAudioStop();
      audio.src='/api/v1/audio/diagnostic.mp3';
      $('#player-state').textContent='Buffering synthetic test tone…';
      await audio.play();
    }
    if(button.id==='audio-stop'){if(typeof localAudioStop==='function')localAudioStop();audio.pause();audio.removeAttribute('src');audio.load();$('#audio-play span').textContent='Test audio';$('#player-state').textContent='Synthetic test tone · no radio reception';}
  }catch(error){toast(error.message);}
});
document.addEventListener('input',event=>{
  if(event.target.id==='mode-select'&&$('#selected-mode')) $('#selected-mode').textContent=event.target.value;
  if(event.target.id==='channel-search'){
    const query=event.target.value.toLowerCase();
    $$('.channel-row').forEach(row=>{const target=row.closest('.vhf-channel-choice')||row;target.hidden=!row.textContent.toLowerCase().includes(query);});
  }
  if(event.target.id==='audio-volume')audio.volume=Number(event.target.value);
});
document.addEventListener('submit',async event=>{
  const form=event.target;
  if(!['preset-form','settings-form'].includes(form.id))return;
  event.preventDefault();
  try{
    if(form.id==='preset-form'){
      await api('presets',{method:'POST',body:JSON.stringify({module:page().dataset.page,name:new FormData(form).get('name'),frequency_hz:selectedHz,mode:$('#mode-select').value})});
      form.reset();await refreshPresets();toast('Preset saved. The receiver has not been tuned.');
    } else {
      await api('preferences',{method:'POST',body:JSON.stringify(Object.fromEntries(new FormData(form)))});
      $('#settings-dialog').close();toast('Preferences saved.');
    }
  }catch(error){toast(error.message);}
});
audio.volume=0.5;
audio.addEventListener('playing',()=>{if(audio.paused||!audio.getAttribute('src'))return;const live=audio.getAttribute('src').includes('/live.mp3');$('#player-state').textContent=live?'Playing live '+(lastState?.receiver.mode||'audio')+' · this device only':'Playing synthetic test tone · this device only';$('#audio-play span').textContent=live?'Test audio':'Pause';});
audio.addEventListener('pause',()=>{$('#audio-play span').textContent='Test audio';if(audio.getAttribute('src'))$('#player-state').textContent='Audio paused · this device only';});
audio.addEventListener('ended',()=>{$('#audio-play span').textContent='Test audio';$('#player-state').textContent='Test complete · no radio reception';});
audio.addEventListener('error',()=>{$('#player-state').textContent='Audio unavailable. Check connection and try again.';});
audio.addEventListener('waiting',()=>{$('#player-state').textContent=audio.getAttribute('src')?.includes('/live.mp3')?'Buffering live receiver audio…':'Buffering synthetic test tone…';});
window.addEventListener('popstate',()=>navigate(location.pathname,false));
window.addEventListener('pagehide',()=>{clearTimeout(pollTimer);socket?.close();audio.pause();});
setupPage();refreshState();connectEvents();
setInterval(ageStatus,1000);
window.addEventListener('online',refreshState);
document.addEventListener('visibilitychange',()=>{if(!document.hidden){ageStatus();refreshState();}});
