"use strict";

// Converter headroom readout and the gain-step measurement view. Display only:
// nothing here sends a receiver command or changes a setting. A draft fills the
// RF gain selector; Apply receiver settings remains the only way to use it.
const gainActiveStates=['receiving','scanning','holding'];
// Series colors validated for this dark surface; rail hits use a reserved status color.
const gainColors={signal:'#338ced',noise:'#e76624',rail:'#dc3c3d',grid:'#294057',ink:'#acbed5',strong:'#edf6ff',surface:'#07101e'};
const gainViews=new WeakMap();
const gainNumber=value=>Number(value).toFixed(1);
const gainSetting=value=>value===null||value===undefined?'automatic gain':gainNumber(value)+' dB';

function railText(fraction,samples) {
  if(!samples)return 'None';
  const percent=fraction*100;
  return percent>=0.1?percent.toFixed(1)+' %':percent>=0.001?percent.toFixed(3)+' %':'Under 0.001 %';
}
function renderConverter(receiver) {
  const box=document.querySelector('#vhf-converter');if(!box)return;
  const set=(id,text)=>{const el=document.querySelector('#'+id);if(el)el.textContent=text;};
  const metric=gainActiveStates.includes(receiver.state)?receiver.metrics:null;
  const has=Boolean(metric)&&Number.isFinite(metric.adc_headroom_db);
  set('vhf-level-avg',metric&&Number.isFinite(metric.signal_dbfs_avg)?'2 s average '+gainNumber(metric.signal_dbfs_avg)+' dBFS':'2 s average —');
  set('vhf-snr-avg',metric&&Number.isFinite(metric.above_noise_db_avg)?'2 s average '+gainNumber(metric.above_noise_db_avg)+' dB':'2 s average —');
  set('vhf-noise',metric&&Number.isFinite(metric.noise_dbfs_avg)?'Noise floor '+gainNumber(metric.noise_dbfs_avg)+' dBFS':'Noise floor —');
  const state=has&&['ok','close','clipping'].includes(metric.converter_state)?metric.converter_state:'unknown';
  box.dataset.converter=state;
  const seconds=has?Math.max(1,Math.round(metric.hold_seconds)):0;
  set('vhf-headroom',has?gainNumber(metric.adc_headroom_db)+' dB':'—');
  set('vhf-peak',has?'Largest sample '+gainNumber(metric.adc_peak_hold_dbfs)+' dBFS':'Largest sample —');
  set('vhf-rail',has?railText(metric.clipped_hold_fraction,metric.clipped_hold_samples):'—');
  set('vhf-rail-count',has?(metric.clipped_hold_samples?metric.clipped_hold_samples.toLocaleString()+' samples in '+seconds+' s':'Measured over '+seconds+' s'):'No live samples');
  const words={ok:['OK','Room to spare'],close:['Close to limit','Under 6 dB of headroom'],clipping:['Clipping','Reduce RF gain'],unknown:['—','No live samples']}[state];
  set('vhf-converter-state',words[0]);set('vhf-converter-advice',words[1]);
}

// Returns '' when a measurement can start, 'running' while one runs, else the reason it cannot.
function gainSweepBlocked(receiver,pageId,controllerId) {
  const active=gainActiveStates.includes(receiver.state);
  if(active&&receiver.gain_sweep?.state==='running')return 'running';
  if(!active)return 'Start reception on one frequency first.';
  if(receiver.task!==pageId)return 'Another section is using the receiver. Start reception here first.';
  if(receiver.owner_client_id!==controllerId)return 'Another browser controls the receiver. Use Take control & apply settings first.';
  if(receiver.scan||receiver.state!=='receiving')return 'Stop the scan and listen on one frequency first.';
  const steps=receiver.identity?.gain_steps_db?.length||0;
  if(!steps)return 'This tuner reports no manual gain steps.';
  const needed=Math.ceil(steps*2.2+5);
  if((receiver.remaining_seconds??0)<needed)return 'Less than about '+needed+' seconds of listening time remain. Start reception again first.';
  return '';
}

function gainSweepFloor(sweep) {
  if(Number.isFinite(sweep.recommendation?.converter_floor_dbfs))return sweep.recommendation.converter_floor_dbfs;
  const clean=sweep.results.filter(r=>r.valid&&!r.clipped_samples).map(r=>r.noise_dbfs);
  return clean.length?Math.max(Math.min(...clean),sweep.ideal_floor_dbfs??-200):null;
}
function gainSweepAdvice(sweep) {
  const advice=sweep.recommendation,done=sweep.results.length;
  if(sweep.state==='running')return {headline:'Measuring…',detail:'Step '+Math.min(done+1,sweep.steps)+' of '+sweep.steps+'. A suggestion appears when every step has been measured.',gain:null};
  if(sweep.state!=='complete'||!advice)return {headline:'Measurement interrupted',detail:done+' of '+sweep.steps+' steps were measured before it stopped, so no gain is suggested. The partial readings are listed below.',gain:null};
  const rail=advice.clipped_from_db===null?' No step reached the converter\'s limits.':' Rail hits began at '+gainNumber(advice.clipped_from_db)+' dB; stay below that.';
  if(advice.basis==='none')return {headline:'No gain suggested',detail:'Every measured step had rail hits. That is not a gain problem: look for a very strong nearby signal, or interference entering through the USB cable or power.',gain:null};
  const same=advice.gain_db===sweep.restore_gain_db?' That is the gain already set.':'';
  if(advice.basis==='signal')return {headline:'Suggested gain: '+gainNumber(advice.gain_db)+' dB',gain:advice.gain_db,
    detail:'A steady signal was present. '+gainNumber(advice.gain_db)+' dB is the lowest step within 1 dB of the best reading ('+gainNumber(advice.best_above_noise_db)+' dB above noise); more gain adds nothing and uses up headroom.'+rail+same+' Valid only if the same station transmitted throughout.'};
  const why=advice.signal==='intermittent'?'Traffic came and went during the measurement, so the signal readings cannot be compared between steps.':'No steady signal was present.';
  const rule=advice.noise_rise_reached?gainNumber(advice.gain_db)+' dB is the lowest step where the noise floor stands at least 10 dB above the converter\'s own floor ('+gainNumber(advice.noise_rise_db)+' dB here). Beyond that, more gain improves weak signals by under half a decibel.':
    'The noise floor never rose 10 dB above the converter\'s own floor without rail hits, so the highest clean step, '+gainNumber(advice.gain_db)+' dB, is the starting point.';
  return {headline:'Noise floor only · starting point '+gainNumber(advice.gain_db)+' dB',gain:advice.gain_db,
    detail:why+' '+rule+rail+same+' For a measured best gain, repeat on a station that transmits continuously.'};
}

function drawGainChart(canvas) {
  const view=gainViews.get(canvas);if(!view)return;
  const sweep=view.sweep,ctx=canvas.getContext('2d');
  const w=Math.max(280,Math.round(canvas.clientWidth)),h=260,ratio=Math.min(window.devicePixelRatio||1,2);
  if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);}
  ctx.setTransform(ratio,0,0,ratio,0,0);
  const narrow=w<500,left=narrow?38:46,right=w-14,top=44,bottom=h-38,pw=right-left,ph=bottom-top;
  ctx.fillStyle=gainColors.surface;ctx.fillRect(0,0,w,h);
  ctx.font=(narrow?'12':'13')+'px system-ui';ctx.lineWidth=1;
  const points=sweep?sweep.results.filter(r=>r.valid):[];
  if(!points.length){ctx.fillStyle=gainColors.ink;ctx.textAlign='center';ctx.fillText(sweep?'Waiting for the first step':'No measurement yet',(left+right)/2,top+ph/2);view.points=[];return;}
  const floor=gainSweepFloor(sweep);
  const rise=r=>floor===null?0:Math.max(0,r.noise_dbfs-floor);
  const low=sweep.gain_min_db??points[0].gain_db,high=Math.max(sweep.gain_max_db??points.at(-1).gain_db,low+1);
  const top_db=Math.max(30,10*Math.ceil(Math.max(...points.map(r=>Math.max(r.above_noise_db,rise(r))))/10));
  const x=gain=>left+(gain-low)/(high-low)*pw,y=db=>bottom-Math.max(0,Math.min(top_db,db))/top_db*ph;
  // Steps with rail hits: a light wash plus a cross on the baseline, never color alone.
  points.forEach((r,i)=>{
    if(!r.clipped_samples)return;
    const from=i?(x(points[i-1].gain_db)+x(r.gain_db))/2:left,to=i<points.length-1?(x(r.gain_db)+x(points[i+1].gain_db))/2:right;
    ctx.fillStyle=gainColors.rail+'1f';ctx.fillRect(from,top,to-from,ph);
  });
  ctx.strokeStyle=gainColors.grid;ctx.fillStyle=gainColors.ink;ctx.textAlign='right';
  for(let db=0;db<=top_db;db+=10){ctx.fillText(String(db),left-7,y(db)+4);ctx.beginPath();ctx.moveTo(left,y(db));ctx.lineTo(right,y(db));ctx.stroke();}
  ctx.textAlign='left';ctx.fillText('dB',4,top-10);
  ctx.textAlign='center';
  for(let gain=Math.ceil(low/10)*10;gain<=high;gain+=10)ctx.fillText(String(gain),x(gain),bottom+16);
  ctx.fillText('RF gain · dB',(left+right)/2,h-5);
  // The gain that is set and the suggested gain, each named on its own row above the plot.
  const suggested=sweep.recommendation?.gain_db,applied=view.setGain;
  const marks=[];
  if(Number.isFinite(suggested))marks.push({gain:suggested,label:(suggested===applied?'Set · suggested ':'Suggested ')+gainNumber(suggested),color:gainColors.strong,row:14});
  if(Number.isFinite(applied)&&applied!==suggested&&applied>=low&&applied<=high)marks.push({gain:applied,label:'Set '+gainNumber(applied),color:gainColors.ink,row:30});
  // The lower mark's name reads leftward and the higher one's rightward, so neither crosses the other's line.
  const lowest=Math.min(...marks.map(mark=>mark.gain));
  for(const mark of marks){
    const at=x(mark.gain),width=ctx.measureText(mark.label).width+6;
    let side=marks.length>1?(mark.gain===lowest?'right':'left'):at>left+pw*.6?'right':'left';
    if(side==='right'&&at-width<2)side='left';else if(side==='left'&&at+width>w-2)side='right';
    ctx.strokeStyle=mark.color;ctx.beginPath();ctx.moveTo(at,mark.row+5);ctx.lineTo(at,bottom);ctx.stroke();
    ctx.fillStyle=mark.color;ctx.textAlign=side;ctx.fillText(mark.label,at+(side==='right'?-6:6),mark.row+4);
  }
  const series=[{key:'noise',label:'Noise floor',value:rise},{key:'signal',label:'Signal',value:r=>r.above_noise_db}];
  const markers=pw/Math.max(1,points.length-1)>=14;
  for(const item of series){
    ctx.strokeStyle=gainColors[item.key];ctx.lineWidth=2;ctx.lineJoin='round';ctx.lineCap='round';ctx.beginPath();
    points.forEach((r,i)=>{if(i)ctx.lineTo(x(r.gain_db),y(item.value(r)));else ctx.moveTo(x(r.gain_db),y(item.value(r)));});ctx.stroke();
    points.forEach((r,i)=>{
      if(!markers&&i!==view.hover)return;
      const cx=x(r.gain_db),cy=y(item.value(r)),radius=i===view.hover?6:4;
      ctx.fillStyle=gainColors.surface;ctx.beginPath();ctx.arc(cx,cy,radius+2,0,2*Math.PI);ctx.fill();
      ctx.fillStyle=gainColors[item.key];ctx.beginPath();
      if(item.key==='noise')ctx.rect(cx-radius+.5,cy-radius+.5,2*radius-1,2*radius-1);else ctx.arc(cx,cy,radius,0,2*Math.PI);
      ctx.fill();
    });
  }
  ctx.lineWidth=1.5;ctx.strokeStyle=gainColors.rail;
  for(const r of points.filter(r=>r.clipped_samples)){const cx=x(r.gain_db);ctx.beginPath();ctx.moveTo(cx-4,bottom-4);ctx.lineTo(cx+4,bottom+4);ctx.moveTo(cx+4,bottom-4);ctx.lineTo(cx-4,bottom+4);ctx.stroke();}
  ctx.lineWidth=1;
  // Name each line at its end when the two ends sit well apart; the legend always names both.
  const last=points.at(-1),ends=series.map(item=>y(item.value(last)));
  if(!narrow&&Math.abs(ends[0]-ends[1])>=18){ctx.fillStyle=gainColors.ink;ctx.textAlign='right';series.forEach((item,i)=>ctx.fillText(item.label,x(last.gain_db)-9,Math.max(top+10,ends[i]-9)));}
  if(view.hover!==null&&points[view.hover]){const at=x(points[view.hover].gain_db);ctx.strokeStyle=gainColors.strong;ctx.beginPath();ctx.moveTo(at,top);ctx.lineTo(at,bottom);ctx.stroke();}
  view.points=points.map(r=>({x:x(r.gain_db),result:r,rise:rise(r)}));
}
function gainReadout(panel,point) {
  const target=panel.querySelector('[data-gain-readout]');if(!target)return;
  if(!point){target.textContent='Point at or tap the chart to read one step. Every value is also in the table.';return;}
  const r=point.result;
  target.textContent=gainNumber(r.gain_db)+' dB gain · signal '+gainNumber(r.above_noise_db)+' dB above noise · noise floor '+gainNumber(r.noise_dbfs)+' dBFS, '+gainNumber(point.rise)+' dB above the converter\'s own · largest sample '+gainNumber(r.adc_peak_dbfs)+' dBFS · rail hits '+railText(r.clipped_fraction,r.clipped_samples).toLowerCase()+'.';
}
function gainChartView(canvas,panel) {
  if(gainViews.has(canvas))return gainViews.get(canvas);
  const view={sweep:null,setGain:null,hover:null,points:[]};
  gainViews.set(canvas,view);
  const aim=event=>{
    if(!view.points.length)return;
    const rect=canvas.getBoundingClientRect(),at=event.clientX-rect.left;
    let best=0;view.points.forEach((p,i)=>{if(Math.abs(p.x-at)<Math.abs(view.points[best].x-at))best=i;});
    if(best!==view.hover){view.hover=best;drawGainChart(canvas);}
    gainReadout(panel,view.points[best]);
  };
  canvas.addEventListener('pointermove',aim);canvas.addEventListener('pointerdown',aim);
  canvas.addEventListener('pointerleave',()=>{view.hover=null;drawGainChart(canvas);gainReadout(panel,null);});
  return view;
}

function renderGainSweep(receiver,pageId,controllerId) {
  const panel=document.querySelector('.gain-panel');if(!panel)return;
  const q=selector=>panel.querySelector(selector);
  const sweep=receiver.gain_sweep,blocked=gainSweepBlocked(receiver,pageId,controllerId);
  const stale=sweep?.state==='running'&&blocked!=='running';
  const steps=receiver.identity?.gain_steps_db?.length||0;
  q('[data-gain-state]').textContent=blocked==='running'?
    'Measuring step '+Math.min(sweep.results.length+1,sweep.steps)+' of '+sweep.steps+' · '+gainNumber(sweep.current_gain_db)+' dB · audio is paused. Stop receiver cancels. Your setting ('+gainSetting(sweep.restore_gain_db)+') returns when it ends.':
    blocked||'Ready: about '+Math.round(steps*2)+' seconds on '+(receiver.frequency_hz/1e6).toFixed(3)+' MHz. Audio pauses, then listening resumes at '+gainSetting(receiver.configured_gain_db)+'.';
  const result=q('[data-gain-result]');result.hidden=!sweep;
  if(!sweep)return;
  const canvas=q('#gain-sweep-chart'),view=gainChartView(canvas,panel);
  const setGain=sweep.state==='running'?sweep.restore_gain_db:gainActiveStates.includes(receiver.state)&&receiver.task===sweep.task?receiver.configured_gain_db:sweep.restore_gain_db;
  const here=sweep.task===pageId,select=document.querySelector('#vhf-gain');
  const available=gain=>here&&Boolean(select)&&[...select.options].some(option=>option.value===String(gain));
  const key=[receiver.boot_id,sweep.started_at,sweep.state,sweep.results.length,setGain,here,select?.options.length,stale].join(':');
  if(result.dataset.key===key)return;
  result.dataset.key=key;
  const advice=stale?{headline:'Receiver status is stale',detail:'The measurement\'s outcome is unknown until the receiver reports again.',gain:null}:gainSweepAdvice(sweep);
  q('[data-gain-headline]').textContent=advice.headline;q('[data-gain-advice]').textContent=advice.detail;
  const words={running:'Running',complete:'Completed',interrupted:'Interrupted'}[sweep.state]||sweep.state;
  q('[data-gain-summary]').textContent=words+' '+new Date((sweep.ended_at||sweep.started_at)*1000).toLocaleTimeString()+' · '+(sweep.frequency_hz/1e6).toFixed(3)+' MHz '+sweep.mode+' · '+sweep.results.length+' of '+sweep.steps+' steps · '+sweep.step_seconds+' s each · gain setting '+gainSetting(sweep.restore_gain_db)+' · '+sweep.ppm+' ppm'+(here?'':' · measured in another section ('+sweep.task+'); drafts are offered there');
  const use=q('[data-gain-use]');use.disabled=advice.gain===null||!available(advice.gain);
  if(advice.gain===null)delete use.dataset.gainDraft;else use.dataset.gainDraft=String(advice.gain);
  use.textContent=advice.gain===null?'Use suggested gain as draft':'Use '+gainNumber(advice.gain)+' dB as draft';
  const floor=gainSweepFloor(sweep),body=q('[data-gain-rows]');body.replaceChildren();
  for(const r of sweep.results){
    const row=document.createElement('tr');
    const note=r.gain_db===advice.gain?'Suggested':r.gain_db===setGain?'Set now':'';
    if(note)row.dataset.mark=note==='Suggested'?'suggested':'set';
    const cells=r.valid?[gainNumber(r.gain_db)+' dB'+(note?' · '+note:''),gainNumber(r.above_noise_db)+' dB',
      gainNumber(r.noise_dbfs)+' dBFS'+(floor===null?'':' (+'+gainNumber(Math.max(0,r.noise_dbfs-floor))+')'),gainNumber(r.adc_peak_dbfs)+' dBFS',
      r.clipped_samples?'× '+railText(r.clipped_fraction,r.clipped_samples):'None']:[gainNumber(r.gain_db)+' dB','No samples','—','—','—'];
    for(const value of cells){const cell=document.createElement('td');cell.textContent=value;row.append(cell);}
    const cell=document.createElement('td'),button=document.createElement('button');
    button.textContent='Draft';button.dataset.gainDraft=String(r.gain_db);button.disabled=!r.valid||!available(r.gain_db);
    button.setAttribute('aria-label','Use '+gainNumber(r.gain_db)+' dB as the RF gain draft');cell.append(button);row.append(cell);body.append(row);
  }
  view.sweep=sweep;view.setGain=setGain;view.hover=null;drawGainChart(canvas);gainReadout(panel,null);
  const clipped=sweep.results.filter(r=>r.clipped_samples).length;
  canvas.setAttribute('aria-label','Gain measurement chart: '+sweep.results.length+' steps'+(sweep.results.length?' from '+gainNumber(sweep.results[0].gain_db)+' to '+gainNumber(sweep.results.at(-1).gain_db)+' dB':'')+', '+clipped+' with rail hits. '+advice.headline+'. Every value is in the table below.');
}
document.addEventListener('click',event=>{
  const button=event.target.closest('button[data-gain-draft]');if(!button||button.disabled)return;
  const select=document.querySelector('#vhf-gain');if(!select)return;
  select.value=button.dataset.gainDraft;select.dispatchEvent(new Event('input',{bubbles:true}));
  if(typeof toast==='function')toast('RF gain draft set to '+gainNumber(button.dataset.gainDraft)+' dB. Apply receiver settings to use it.');
});
window.addEventListener('resize',()=>{const canvas=document.querySelector('#gain-sweep-chart');if(canvas&&gainViews.has(canvas))drawGainChart(canvas);});
