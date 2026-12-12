"use strict";
const controllerId=sessionStorage.getItem('sdr-controller')||crypto.randomUUID();
sessionStorage.setItem('sdr-controller',controllerId);
let liveWanted=false,liveKey=null,radioCommandPending=false;
const liveStates=['receiving','scanning','holding'];
function localAudioStop(){liveWanted=false;liveKey=null;audio.pause();audio.removeAttribute('src');audio.load();setText('player-state','Audio stopped on this device.');setText('live-play','Listen live');}
function setupVHF(){
  if(!$('#vhf-state'))return;
  const r=lastState?.receiver;
  const gains=r?.identity?.gain_steps_db||[];
  $('#vhf-ppm').value=r?.calibration_ppm??0;
  if($('#vhf-deemphasis'))$('#vhf-deemphasis').value=r?.deemphasis?'on':'off';
  if($('#vhf-gain').options.length===1)for(const gain of gains){const option=document.createElement('option');option.value=gain;option.textContent=gain.toFixed(1)+' dB';$('#vhf-gain').append(option);}
  if(page().dataset.page==='aircraft-voice'&&r?.task!=='aircraft-voice'&&gains.includes(28))$('#vhf-gain').value='28';
  if(r?.task===page().dataset.page){
    $('#vhf-gain').value=r.configured_gain_db===null?'auto':String(r.configured_gain_db);
    $('#vhf-squelch').value=r.squelch_db??6;
    $('#vhf-ppm').value=r.identity?.frequency_correction_ppm??0;
    $('#vhf-duration').value=String(r.duration_seconds||1800);
    if(r.scan){$('#vhf-dwell').value=r.scan.dwell;$('#vhf-hang').value=r.scan.hang;}
    setText('vhf-squelch-value',Number($('#vhf-squelch').value)===0?'Open':$('#vhf-squelch').value+' dB above noise');
  }
}
function renderReceiverSettings(state){
  const button=$('#vhf-apply-settings');if(!button)return;
  const r=state.receiver,active=liveStates.includes(r.state),sameTask=r.task===page().dataset.page;
  const other=active&&sameTask&&r.owner_client_id!==controllerId;
  const sweeping=active&&r.gain_sweep?.state==='running';
  if(other)button.dataset.takeover='true';else delete button.dataset.takeover;
  button.textContent=radioCommandPending?'Applying…':other?'Take control & apply settings':'Apply receiver settings';
  const squelch=Number($('#vhf-squelch').value);
  setText('vhf-squelch-value',squelch===0?'Open':squelch+' dB above noise');
  let note='Start reception before applying settings.';
  if(active&&!sameTask)note='Start reception in this section before applying its settings.';
  else if(active&&r.scan?.compare)note='Wait for the channel comparison to finish before applying settings.';
  else if(sweeping)note='Wait for the gain measurement to finish, or press Stop receiver, before applying settings.';
  else if(active){
    const applied=r.squelch_db===0?'Open (0 dB)':r.squelch_db+' dB above noise';
    const emphasis=$('#vhf-deemphasis');
    const dirty=squelch!==r.squelch_db||$('#vhf-gain').value!==(r.configured_gain_db===null?'auto':String(r.configured_gain_db))||Number($('#vhf-ppm').value)!==r.identity?.frequency_correction_ppm||(emphasis&&(emphasis.value==='on')!==!!r.deemphasis);
    note='Applied squelch: '+applied+'. Calibration: '+r.identity.frequency_correction_ppm+' ppm. '+(emphasis?'De-emphasis: '+(r.deemphasis?'On':'Off')+'. ':'')+(dirty?'Changes not applied. ':'')+
      (other?'Take control & apply settings transfers control to this browser. ':'')+
      'Apply keeps the current frequency and listening timer; audio briefly reconnects.';
  }
  setText('vhf-settings-state',note);
}
function renderVHF(state){
  const r=state.receiver,active=liveStates.includes(r.state),listening=['receiving','holding'].includes(r.state);
  const sweeping=active&&r.gain_sweep?.state==='running';
  $('#global-radio-stop').disabled=!active||radioCommandPending;
  $('#live-play').disabled=!active;
  if($('#vhf-state')){
    if($('#vhf-gain').options.length===1&&r.identity?.gain_steps_db?.length)setupVHF();
    const labels={receiving:'Receiving',scanning:'Scanning',holding:'Holding on activity',idle:'Idle',backend_stale:'Status stale'};
    setText('vhf-state',sweeping?'Measuring gain steps':labels[r.state]||r.state.replaceAll('_',' '));setText('vhf-owner',r.owner?(r.owner+(r.owner_client_id===controllerId?' · this browser':' · another browser')):'Unclaimed');
    setText('vhf-remaining',active?Math.ceil((r.remaining_seconds||0)/60)+' min':'—');setText('vhf-reason',(active&&r.task!==page().dataset.page?'Another section is using the receiver ('+r.task+'). Start reception to switch. ':'')+r.reason);
    setText('vhf-frequency',active&&r.frequency_hz?(r.frequency_hz/1e6).toFixed(3):'—');
    setText('vhf-bandwidth',active&&r.rf_bandwidth_hz?'Applied RF filter: '+(r.rf_bandwidth_hz/1000)+' kHz total (±'+(r.rf_bandwidth_hz/2000)+' kHz) · voice audio: 250–3,400 Hz.':'RF filter: '+(page().dataset.page==='aircraft-voice'?'8':'16')+' kHz total · applies when reception starts.');
    setText('vhf-gain-state',sweeping?'Gain measurement: RTL AGC Off · Tuner AGC Off · now at '+r.gain_sweep.current_gain_db+' dB. Your setting ('+(r.configured_gain_db===null?'automatic gain':r.configured_gain_db+' dB')+') returns when it ends.':active&&r.rtl_agc!==null?'RTL AGC: '+(r.rtl_agc?'On':'Off')+' · Tuner AGC: '+(r.tuner_agc?'On':'Off · manual '+r.configured_gain_db+' dB')+'. Audio leveling is separate.':'Numeric gain disables tuner AGC. RTL AGC is off during reception.');
    setText('vhf-ppm-help','Receiver clock calibration, not a per-channel tuning step. 1 ppm ≈ '+((r.frequency_hz||selectedHz)/1e6).toFixed(1)+' Hz here. Applied changes are saved for this dongle across pages/restarts.'+(r.calibration_error?' '+r.calibration_error:''));
    const channel=$$('.channel-row').find(x=>Number(x.dataset.hz)===r.frequency_hz);
    setText('vhf-channel',active?(channel?(page().dataset.page!=='marine-vhf'?'':'CH ')+channel.dataset.label:'Carrier · '+r.task):'No active carrier');
    setText('vhf-rx-badge',sweeping?'GAIN TEST':listening?'LIVE '+r.mode:r.state==='scanning'?'SCAN':'IDLE');
    const metric=r.metrics;setText('vhf-level',metric?metric.signal_dbfs.toFixed(1)+' dBFS':'—');setText('vhf-snr',metric?metric.above_noise_db.toFixed(1)+' dB':'—');setText('vhf-gate',metric?(metric.squelch_open?'Open':'Closed'):'—');
    setText('vhf-samples',active?(r.samples_acquired||0).toLocaleString()+' IQ samples · '+(r.queue_dropped_samples||0)+' samples dropped by software queue · USB transport loss unmeasured':'Acquisition stopped. USB transport loss is not measured.');
    setText('vhf-spectrum-caption',metric?'Live ±96 kHz · relative dBFS per FFT bin · '+new Date(r.observed_at*1000).toLocaleTimeString():'No current spectrum.');
    setText('vhf-scan-state',r.scan?'Scan '+r.scan.phase+' · '+(r.scan.index+1)+' / '+r.scan.frequencies.length+' selected carriers':'Scan visits selected channels in sequence; it does not monitor them simultaneously.');
    const other=active&&r.owner_client_id!==controllerId;
    $('#vhf-takeover').hidden=!other;
    renderReceiverSettings(state);
    $$('[data-vhf-action]').forEach(b=>{const action=b.dataset.vhfAction;b.disabled=radioCommandPending||!state.vhf_available||(!r.identity&&action!=='stop')||(other&&!b.dataset.takeover&&action!=='stop')||(['settings','stop'].includes(action)&&!active)||(action==='resume'&&(!r.scan||r.scan.compare||r.task!==page().dataset.page))||(action==='settings'&&(r.scan?.compare||sweeping||r.task!==page().dataset.page))||(action==='gain_sweep'&&gainSweepBlocked(r,page().dataset.page,controllerId)!=='')||(action==='record'&&recordBlocked(r,page().dataset.page,controllerId)!=='')||(action==='record_stop'&&recordBlocked(r,page().dataset.page,controllerId)!=='running');});
    const tbody=$('#vhf-history');tbody.replaceChildren();
    for(const observation of (r.history||[]).slice(0,12)){
      const tr=document.createElement('tr');for(const value of [new Date(observation.at*1000).toLocaleTimeString(),(observation.frequency_hz/1e6).toFixed(3),observation.signal_dbfs+' dBFS',observation.above_noise_db+' dB']){const td=document.createElement('td');td.textContent=value;tr.append(td);}tbody.append(tr);
    }
    if(!tbody.children.length){const tr=document.createElement('tr'),td=document.createElement('td');td.colSpan=4;td.textContent='No observations yet.';tr.append(td);tbody.append(tr);}
    renderWaterfall(r);
    renderConverter(r);
    renderGainSweep(r,page().dataset.page,controllerId);
    renderRecording(r,page().dataset.page,controllerId);
    renderWeatherComparison(r.weather_comparison);
  }
  syncLive(state);
}
function renderWeatherComparison(comparison){
  const body=$('#weather-comparison-results');if(!body)return;
  body.replaceChildren();
  if(!comparison){setText('weather-comparison-state','No comparison in this receiver session.');return;}
  const gain=comparison.gain_db===null?'automatic gain':comparison.gain_db+' dB gain';
  setText('weather-comparison-state',comparison.state+' · '+comparison.results.length+'/7 measured · '+new Date((comparison.ended_at||comparison.started_at)*1000).toLocaleTimeString()+' · '+gain+' · '+comparison.ppm+' ppm');
  for(const result of [...comparison.results].sort((a,b)=>b.above_noise_db-a.above_noise_db)){
    const row=document.createElement('tr');
    for(const value of [(result.frequency_hz/1e6).toFixed(3),result.signal_dbfs+' dBFS',result.above_noise_db+' dB']){const cell=document.createElement('td');cell.textContent=value;row.append(cell);}
    const cell=document.createElement('td'),button=document.createElement('button');button.textContent='Select';button.dataset.weatherHz=result.frequency_hz;button.setAttribute('aria-label','Select '+(result.frequency_hz/1e6).toFixed(3)+' MHz');cell.append(button);row.append(cell);body.append(row);
  }
}
async function syncLive(state=lastState){
  if(!liveWanted||!state)return;
  const r=state.receiver;
  if(!['receiving','holding'].includes(r.state)){
    if(liveKey){audio.pause();audio.removeAttribute('src');audio.load();liveKey=null;}
    setText('player-state',r.gain_sweep?.state==='running'&&r.state==='scanning'?'Gain measurement running · audio resumes when it ends':r.state==='scanning'?'Scan searching · audio resumes on activity':'Live audio waiting · '+r.reason);return;
  }
  const key=r.boot_id+':'+r.epoch;if(key===liveKey)return;
  audio.pause();audio.removeAttribute('src');audio.load();liveKey=key;
  audio.src='/api/v1/audio/live.mp3?boot_id='+encodeURIComponent(r.boot_id)+'&epoch='+r.epoch;
  setText('player-state','Buffering live '+r.mode+' · '+(r.frequency_hz/1e6).toFixed(3)+' MHz');
  try{await audio.play();setText('live-play','Mute live');}catch(error){if(error.name==='NotAllowedError'){liveWanted=false;setText('player-state','Press Listen live to allow playback on this device.');}else if(error.name!=='AbortError'){liveKey=null;}}
}
async function sendVHF(action,takeover=false){
  if(radioCommandPending||!lastState)return;
  const r=lastState.receiver;
  if(!r.boot_id){toast('Receiver status is unavailable.');return;}
  const value=(id,fallback)=>$('#'+id)?.value??fallback;
  const payload={request_id:crypto.randomUUID(),module:action==='stop'?(r.task||'marine-vhf'):page().dataset.page,action,expected_revision:r.revision,boot_id:r.boot_id,client_id:controllerId,takeover,
    frequency_hz:selectedHz,gain_db:value('vhf-gain','auto')==='auto'?null:Number(value('vhf-gain','auto')),ppm:Number(value('vhf-ppm',0)),squelch_db:Number(value('vhf-squelch',6)),deemphasis:$('#vhf-deemphasis')?$('#vhf-deemphasis').value==='on':null,
    duration_seconds:Number(value('vhf-duration',1800)),frequencies:[...new Set($$('.vhf-scan-choice:checked').map(x=>Number(x.value)))],dwell_seconds:Number(value('vhf-dwell',.8)),hang_seconds:Number(value('vhf-hang',2)),record_seconds:Number(value('record-seconds',30)),note:value('record-note','').trim()};
  const recording=['record','record_stop'].includes(action);
  if(action==='stop')localAudioStop();
  else if(liveWanted&&!recording){audio.pause();audio.removeAttribute('src');audio.load();liveKey=null;}
  radioCommandPending=true;renderVHF(lastState);
  try{await api('receiver/commands',{method:'POST',body:JSON.stringify(payload)});await refreshState();if(['tune','scan','seek','compare'].includes(action)){liveWanted=true;syncLive();}toast(action==='stop'?'Receiver stopped.':action==='settings'?'Receiver settings applied.':action==='gain_sweep'?'Gain measurement started. Audio is paused until it ends.':action==='record'?'Recording started. Listening continues.':action==='record_stop'?'Recording finished and saved.':'Receiver command confirmed.');}
  catch(error){await refreshState();toast(error.message);}
  finally{radioCommandPending=false;renderVHF(lastState);}
}
document.addEventListener('click',async event=>{
  const b=event.target.closest('button');if(!b||b.disabled)return;
  if(b.dataset.vhfAction)await sendVHF(b.dataset.vhfAction,b.dataset.takeover==='true');
  if(b.id==='global-radio-stop')await sendVHF('stop');
  if(b.id==='live-play'){if(liveWanted)localAudioStop();else{liveWanted=true;liveKey=null;syncLive();}}
  if(b.dataset.weatherHz)selectFrequency(Number(b.dataset.weatherHz),'Weather channel','Comparison result · selection only');
  if(b.dataset.vhfPrevious){const choices=$$('.channel-row'),index=choices.findIndex(x=>Number(x.dataset.hz)===selectedHz),next=choices[(Math.max(index,0)+Number(b.dataset.vhfPrevious)+choices.length)%choices.length];selectFrequency(Number(next.dataset.hz),next.dataset.label,next.dataset.purpose);}
  if(b.id==='vhf-scan-presets'){
    const presets=$$('.preset-load');if(!presets.length){toast('Save a preset first.');return;}
    const frequencies=new Set(presets.map(x=>Number(x.dataset.hz)));
    for(const preset of presets){
      if($$('.vhf-scan-choice').some(x=>Number(x.value)===Number(preset.dataset.hz)))continue;
      const row=document.createElement('div');row.className='vhf-channel-choice';
      const checkbox=document.createElement('input');checkbox.type='checkbox';checkbox.className='vhf-scan-choice';checkbox.value=preset.dataset.hz;checkbox.setAttribute('aria-label','Scan preset '+preset.dataset.label);
      const button=document.createElement('button');button.className='channel-row';button.dataset.hz=preset.dataset.hz;button.dataset.label=preset.dataset.label;button.dataset.purpose='Saved preset';
      const label=document.createElement('span');label.textContent=preset.dataset.label;
      const frequency=document.createElement('strong');frequency.textContent=(Number(preset.dataset.hz)/1e6).toFixed(3);
      const description=document.createElement('small');description.textContent='Your saved preset';
      button.append(label,frequency,description);row.append(checkbox,button);$('.channel-list').append(row);
    }
    $$('.vhf-scan-choice').forEach(x=>x.checked=!x.disabled&&frequencies.has(Number(x.value)));
    toast('Saved frequencies selected. Scan requires 2–32 valid carriers and squelch above zero.');
  }
});
document.addEventListener('input',event=>{
  if(event.target.id==='vhf-squelch')setText('vhf-squelch-value',Number(event.target.value)===0?'Open':event.target.value+' dB above noise');
  if(['vhf-squelch','vhf-gain','vhf-ppm','vhf-deemphasis'].includes(event.target.id)&&lastState)renderReceiverSettings(lastState);
});
audio.addEventListener('ended',()=>{if(liveWanted){liveKey=null;setTimeout(()=>syncLive(),1000);}});
setupVHF();
