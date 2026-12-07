"use strict";

// Browser-only history of received FFT snapshots; never sends receiver commands.
const waterfallViews = new WeakMap();
const waterfallColors = [[7,16,30],[22,43,109],[24,157,185],[245,205,73],[255,248,231]];
function spectrumFrame(metric,span) {
  if(!metric)return null;
  const fine=span<=24000&&Array.isArray(metric.fine_spectrum_dbfs);
  const prefix=fine?'fine_spectrum':'spectrum';
  const bins=metric[prefix+'_dbfs'],step=metric[prefix+'_step_hz'],start=metric[prefix+'_start_offset_hz'];
  if(!Array.isArray(bins)||bins.length<2||bins.length>4096||!bins.every(Number.isFinite)||!Number.isFinite(step)||step<=0||!Number.isFinite(start))return null;
  return {bins,step,start,fine};
}
function waterfallColor(db, floor) {
  const value=Math.max(0,Math.min(1,(db-floor)/70))*(waterfallColors.length-1);
  const index=Math.min(waterfallColors.length-2,Math.floor(value)),mix=value-index;
  return waterfallColors[index].map((v,i)=>Math.round(v+(waterfallColors[index+1][i]-v)*mix));
}
class WaterfallView {
  constructor(canvas) {
    this.canvas=canvas;this.rows=[];this.key=null;this.lastAt=0;this.lastSamples=null;
    this.paused=false;this.span=24000;this.floor=-100;this.receiver=null;this.marker=null;
    const panel=canvas.closest('.waterfall-panel');
    panel.querySelector('[data-waterfall-pause]').addEventListener('click',event=>{
      this.paused=!this.paused;
      event.currentTarget.textContent=this.paused?'Resume display':'Pause display';
      event.currentTarget.setAttribute('aria-pressed',String(this.paused));this.draw();
    });
    panel.querySelector('[data-waterfall-clear]').addEventListener('click',()=>{this.rows=[];this.draw();});
    panel.querySelector('[data-waterfall-span]').addEventListener('change',event=>{this.span=Number(event.target.value);this.draw();});
    panel.querySelector('[data-waterfall-floor]').addEventListener('input',event=>{this.floor=Number(event.target.value);this.draw();});
    const spectrum=panel.querySelector('#vhf-spectrum');
    spectrum.addEventListener('pointerdown',event=>{
      const frame=spectrumFrame(this.receiver?.metrics,this.span);if(!frame)return;
      const rect=spectrum.getBoundingClientRect(),left=rect.width<500?52:64;
      const fraction=Math.max(0,Math.min(1,(event.clientX-rect.left-left)/(rect.width-left-14)));
      this.marker=Math.round(((2*fraction-1)*this.span-frame.start)/frame.step)*frame.step+frame.start;this.draw();
    });
    panel.querySelector('[data-spectrum-peak]').addEventListener('click',()=>{
      const frame=spectrumFrame(this.receiver?.metrics,this.span);if(!frame)return;
      let best=-Infinity;
      frame.bins.forEach((db,i)=>{const hz=frame.start+i*frame.step;if(Math.abs(hz)<=Math.min(this.span,12000)&&db>best){best=db;this.marker=hz;}});
      this.draw();
    });
    panel.querySelector('[data-spectrum-draft]').addEventListener('click',()=>{
      if(!this.canDraft)return;
      const field=document.querySelector('#vhf-ppm');if(!field)return;
      field.value=String(this.proposedPPM);field.dispatchEvent(new Event('input',{bubbles:true}));
      if(typeof toast==='function')toast('PPM draft selected. Apply receiver settings to save it.');
    });
  }
  update(receiver) {
    this.receiver=receiver;
    const active=['receiving','holding','scanning'].includes(receiver.state);
    const metric=receiver.metrics,at=receiver.observed_at;
    if(active&&receiver.frequency_hz) {
      const key=[receiver.boot_id,receiver.epoch,receiver.frequency_hz,receiver.mode].join(':');
      if(key!==this.key){this.rows=[];this.lastAt=0;this.lastSamples=null;this.key=key;this.marker=null;}
      this.frequency=receiver.frequency_hz;this.bandwidth=receiver.rf_bandwidth_hz;
      if(!this.paused&&metric&&Array.isArray(metric.spectrum_dbfs)&&metric.spectrum_dbfs.length>1&&
          metric.spectrum_dbfs.length<=4096&&metric.spectrum_dbfs.every(Number.isFinite)&&
          Number.isFinite(at)&&at>this.lastAt&&receiver.samples_acquired!==this.lastSamples&&
          Number.isFinite(metric.spectrum_start_offset_hz)&&metric.spectrum_step_hz>0) {
        this.rows.unshift({at,bins:metric.spectrum_dbfs.slice(),start:metric.spectrum_start_offset_hz,step:metric.spectrum_step_hz,
          fine:spectrumFrame(metric,24000)?.fine?spectrumFrame(metric,24000):null});
        this.lastAt=at;this.lastSamples=receiver.samples_acquired;
        this.rows=this.rows.filter(row=>at-row.at<120).slice(0,240);
      }
    }
    this.draw();
  }
  draw() {
    const canvas=this.canvas,ctx=canvas.getContext('2d');
    const w=Math.max(280,Math.round(canvas.clientWidth)),h=320,ratio=Math.min(window.devicePixelRatio||1,2);
    if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){
      canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);
    }
    ctx.setTransform(ratio,0,0,ratio,0,0);
    const left=w<500?52:64,right=w-14,top=30,bottom=h-32,pw=right-left,ph=bottom-top;
    const panel=canvas.closest('.waterfall-panel'),latest=this.rows[0];
    ctx.fillStyle='#07101e';ctx.fillRect(0,0,w,h);
    // Cache one raster per row/view. Max-bin reduction retains narrow peaks at wide zoom.
    if(latest)for(const row of this.rows){
      const y=top+(latest.at-row.at)/120*ph;
      if(y>=bottom)continue;
      const frame=this.span<=24000&&row.fine?row.fine:row;
      const cacheKey=[this.span,this.floor,pw].join(':');
      if(row.cacheKey!==cacheKey){
        const width=Math.ceil(pw),levels=new Float32Array(width).fill(-150);
        for(let i=0;i<frame.bins.length;i++){
          const offset=frame.start+i*frame.step;
          const x1=Math.max(0,Math.floor((offset-frame.step/2+this.span)/(2*this.span)*width));
          const x2=Math.min(width,Math.ceil((offset+frame.step/2+this.span)/(2*this.span)*width));
          for(let x=x1;x<x2;x++)levels[x]=Math.max(levels[x],frame.bins[i]);
        }
        row.raster=document.createElement('canvas');row.raster.width=width;row.raster.height=1;
        const strip=row.raster.getContext('2d'),pixels=strip.createImageData(width,1);
        levels.forEach((db,x)=>{pixels.data.set([...waterfallColor(db,this.floor),255],x*4);});
        strip.putImageData(pixels,0,0);row.cacheKey=cacheKey;
      }
      ctx.drawImage(row.raster,left,y,pw,Math.min(ph/120,bottom-y));
    }
    ctx.font=(w<500?'12':'15')+'px system-ui';ctx.fillStyle='#acbed5';ctx.strokeStyle='#294057';ctx.lineWidth=1;
    ctx.textAlign='right';
    for(const seconds of [0,30,60,90,120]){
      const y=top+seconds/120*ph;ctx.fillText(seconds===0?'Latest':'−'+seconds+'s',left-8,y+5);
      ctx.beginPath();ctx.moveTo(left,y);ctx.lineTo(right,y);ctx.stroke();
    }
    const center=(left+right)/2;
    if(this.bandwidth){
      ctx.strokeStyle='#63e8e0';ctx.setLineDash([5,5]);
      for(const sign of [-1,1]){const x=center+sign*this.bandwidth/(4*this.span)*pw;ctx.beginPath();ctx.moveTo(x,top);ctx.lineTo(x,bottom);ctx.stroke();}
      ctx.setLineDash([]);
    }
    ctx.strokeStyle='#edf6ff';ctx.beginPath();ctx.moveTo(center,top);ctx.lineTo(center,bottom);ctx.stroke();
    ctx.textAlign='center';ctx.fillText('Frequency · MHz',center,18);
    if(this.frequency)for(const [offset,align] of [[-this.span,'left'],[0,'center'],[this.span,'right']]){
      ctx.textAlign=align;ctx.fillText(((this.frequency+offset)/1e6).toFixed(this.span<=6000?6:3),left+(offset+this.span)/(2*this.span)*pw,h-8);
    }
    if(!latest){ctx.textAlign='center';ctx.fillText(this.paused?'Display paused':'Waiting for fresh spectrum snapshots',center,top+ph/2);}
    const active=['receiving','holding','scanning'].includes(this.receiver?.state);
    const label=this.paused?'Paused display':active?'Live snapshots':'History only · '+(this.receiver?.state||'idle').replaceAll('_',' ');
    panel.querySelector('[data-waterfall-status]').textContent=label;
    panel.querySelector('[data-waterfall-caption]').textContent=latest?
      'Newest row '+new Date(latest.at*1000).toLocaleTimeString()+
      ' · '+this.rows.length+' snapshots · '+(this.span<=24000&&latest.fine?latest.fine.step.toFixed(2)+' Hz averaged FFT':(latest.step/1000).toFixed(1)+' kHz overview')+'. Newest at top; gaps are unobserved time.':
      'Start reception to collect snapshots. History is local to this page and resets when tuning or receiver settings change.';
    panel.querySelector('[data-waterfall-floor-value]').textContent=this.floor+' dBFS';
    panel.querySelector('[data-waterfall-low]').textContent=this.floor+' dBFS';
    panel.querySelector('[data-waterfall-high]').textContent=(this.floor+70)+' dBFS';
    canvas.dataset.rows=String(this.rows.length);
    canvas.setAttribute('aria-label','Waterfall: '+label+(this.frequency?' around '+(this.frequency/1e6).toFixed(3)+' MHz':'')+'. '+this.rows.length+' snapshots, newest at top.');
    this.drawSpectrum(panel,w,ratio);
  }
  drawSpectrum(panel,w,ratio) {
    const canvas=panel.querySelector('#vhf-spectrum'),ctx=canvas.getContext('2d'),h=240;
    canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);ctx.setTransform(ratio,0,0,ratio,0,0);
    const left=w<500?52:64,right=w-14,top=22,bottom=h-32,pw=right-left,ph=bottom-top;
    const active=['receiving','holding','scanning'].includes(this.receiver?.state);
    const frame=active?spectrumFrame(this.receiver.metrics,this.span):null;
    ctx.fillStyle='#07101e';ctx.fillRect(0,0,w,h);ctx.font=(w<500?'12':'15')+'px system-ui';
    ctx.strokeStyle='#294057';ctx.fillStyle='#acbed5';ctx.textAlign='right';
    for(let db=-120;db<=0;db+=30){const y=top-db/120*ph;ctx.fillText(db,left-8,y+4);ctx.beginPath();ctx.moveTo(left,y);ctx.lineTo(right,y);ctx.stroke();}
    const x=hz=>left+(hz+this.span)/(2*this.span)*pw;
    if(frame){
      ctx.fillStyle='#63e8e017';const edge=(this.bandwidth||0)/2;
      ctx.fillRect(Math.max(left,x(-edge)),top,Math.min(right,x(edge))-Math.max(left,x(-edge)),ph);
      ctx.beginPath();ctx.strokeStyle='#4dd9c0';ctx.lineWidth=1.5;let started=false;
      frame.bins.forEach((db,i)=>{const hz=frame.start+i*frame.step;if(Math.abs(hz)>this.span)return;
        const y=top-Math.max(-120,Math.min(0,db))/120*ph;if(!started){ctx.moveTo(x(hz),y);started=true;}else ctx.lineTo(x(hz),y);});ctx.stroke();
      ctx.lineWidth=1;ctx.strokeStyle='#edf6ff';ctx.beginPath();ctx.moveTo(x(0),top);ctx.lineTo(x(0),bottom);ctx.stroke();
      if(this.marker!==null&&Math.abs(this.marker)<=this.span){ctx.strokeStyle='#ffb35c';ctx.beginPath();ctx.moveTo(x(this.marker),top);ctx.lineTo(x(this.marker),bottom);ctx.stroke();}
      ctx.fillStyle='#acbed5';for(const [offset,align] of [[-this.span,'left'],[0,'center'],[this.span,'right']]){
        ctx.textAlign=align;ctx.fillText(((this.frequency+offset)/1e6).toFixed(this.span<=6000?6:3),x(offset),h-8);
      }
    }else{ctx.textAlign='center';ctx.fillText('Waiting for live samples',(left+right)/2,h/2);}
    panel.querySelector('#vhf-spectrum-caption').textContent=frame?
      'Shared zoom ±'+(this.span/1000)+' kHz · '+(frame.fine?frame.step.toFixed(2)+' Hz FFT spacing · ~0.8 s power average':(frame.step/1000)+' kHz overview spacing')+' · dBFS per bin.':'No current spectrum.';
    const applied=this.receiver?.identity?.frequency_correction_ppm??0;
    this.proposedPPM=this.marker===null?null:Math.round(applied-this.marker/(this.frequency/1e6));
    const markerIndex=frame&&this.marker!==null?Math.round((this.marker-frame.start)/frame.step):-1;
    const noise=frame?[...frame.bins].sort((a,b)=>a-b)[Math.floor(frame.bins.length/2)]:0;
    this.canDraft=Boolean(frame?.fine&&this.marker!==null&&this.receiver?.task==='marine-weather'&&!this.receiver.scan&&
      frame.bins[markerIndex]-noise>=10&&this.proposedPPM>=-100&&this.proposedPPM<=100);
    panel.querySelector('[data-spectrum-peak]').disabled=!frame;
    panel.querySelector('[data-spectrum-draft]').disabled=!this.canDraft;
    panel.querySelector('[data-spectrum-marker]').textContent=frame&&this.marker!==null?
      'Marker '+((this.frequency+this.marker)/1e6).toFixed(6)+' MHz · '+(this.marker>=0?'+':'')+this.marker.toFixed(1)+' Hz ('+(this.marker/(this.frequency/1e6)).toFixed(2)+' ppm from channel). Applied '+applied+' ppm.':
      'Click/tap the spectrum or Find peak to place a measurement marker. This does not retune.';
  }
}
function renderWaterfall(receiver) {
  const canvas=document.querySelector('#vhf-waterfall');if(!canvas)return;
  if(!waterfallViews.has(canvas))waterfallViews.set(canvas,new WaterfallView(canvas));
  waterfallViews.get(canvas).update(receiver);
}
window.addEventListener('resize',()=>{
  const canvas=document.querySelector('#vhf-waterfall');
  if(canvas&&waterfallViews.has(canvas))waterfallViews.get(canvas).draw();
});
