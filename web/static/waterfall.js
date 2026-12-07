"use strict";

// Browser-only history of received FFT snapshots; never sends receiver commands.
const waterfallViews = new WeakMap();
const waterfallColors = [[7,16,30],[22,43,109],[24,157,185],[245,205,73],[255,248,231]];
function waterfallColor(db, floor) {
  const value=Math.max(0,Math.min(1,(db-floor)/70))*(waterfallColors.length-1);
  const index=Math.min(waterfallColors.length-2,Math.floor(value)),mix=value-index;
  return waterfallColors[index].map((v,i)=>Math.round(v+(waterfallColors[index+1][i]-v)*mix));
}
class WaterfallView {
  constructor(canvas) {
    this.canvas=canvas;this.rows=[];this.key=null;this.lastAt=0;this.lastSamples=null;
    this.paused=false;this.span=24000;this.floor=-100;this.receiver=null;
    const panel=canvas.closest('.waterfall-panel');
    panel.querySelector('[data-waterfall-pause]').addEventListener('click',event=>{
      this.paused=!this.paused;
      event.currentTarget.textContent=this.paused?'Resume display':'Pause display';
      event.currentTarget.setAttribute('aria-pressed',String(this.paused));this.draw();
    });
    panel.querySelector('[data-waterfall-clear]').addEventListener('click',()=>{this.rows=[];this.draw();});
    panel.querySelector('[data-waterfall-span]').addEventListener('change',event=>{this.span=Number(event.target.value);this.draw();});
    panel.querySelector('[data-waterfall-floor]').addEventListener('input',event=>{this.floor=Number(event.target.value);this.draw();});
  }
  update(receiver) {
    this.receiver=receiver;
    const active=['receiving','holding','scanning'].includes(receiver.state);
    const metric=receiver.metrics,at=receiver.observed_at;
    if(active&&receiver.frequency_hz) {
      const key=[receiver.boot_id,receiver.epoch,receiver.frequency_hz,receiver.mode].join(':');
      if(key!==this.key){this.rows=[];this.lastAt=0;this.lastSamples=null;this.key=key;}
      this.frequency=receiver.frequency_hz;this.bandwidth=receiver.rf_bandwidth_hz;
      if(!this.paused&&metric&&Array.isArray(metric.spectrum_dbfs)&&metric.spectrum_dbfs.length>1&&
          metric.spectrum_dbfs.length<=4096&&metric.spectrum_dbfs.every(Number.isFinite)&&
          Number.isFinite(at)&&at>this.lastAt&&receiver.samples_acquired!==this.lastSamples&&
          Number.isFinite(metric.spectrum_start_offset_hz)&&metric.spectrum_step_hz>0) {
        this.rows.unshift({at,bins:metric.spectrum_dbfs.slice(),start:metric.spectrum_start_offset_hz,step:metric.spectrum_step_hz});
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
    // Each row is a snapshot, not a continuous recording. Missing seconds stay blank.
    if(latest)for(const row of this.rows){
      const y=top+(latest.at-row.at)/120*ph;
      if(y>=bottom)continue;
      for(let i=0;i<row.bins.length;i++){
        const offset=row.start+i*row.step;
        const x1=left+Math.max(0,(offset-row.step/2+this.span)/(2*this.span))*pw;
        const x2=left+Math.min(1,(offset+row.step/2+this.span)/(2*this.span))*pw;
        if(x2<=x1||x1>=right||x2<=left)continue;
        ctx.fillStyle='rgb('+waterfallColor(row.bins[i],this.floor).join(',')+')';
        ctx.fillRect(x1,y,Math.max(1,x2-x1),Math.min(ph/120,bottom-y));
      }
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
      ctx.textAlign=align;ctx.fillText(((this.frequency+offset)/1e6).toFixed(3),left+(offset+this.span)/(2*this.span)*pw,h-8);
    }
    if(!latest){ctx.textAlign='center';ctx.fillText(this.paused?'Display paused':'Waiting for fresh spectrum snapshots',center,top+ph/2);}
    const active=['receiving','holding','scanning'].includes(this.receiver?.state);
    const label=this.paused?'Paused display':active?'Live snapshots':'History only · '+(this.receiver?.state||'idle').replaceAll('_',' ');
    panel.querySelector('[data-waterfall-status]').textContent=label;
    panel.querySelector('[data-waterfall-caption]').textContent=latest?
      'Newest row '+new Date(latest.at*1000).toLocaleTimeString()+
      ' · '+this.rows.length+' snapshots · '+(latest.step/1000).toFixed(1)+' kHz display spacing. Newest at top; gaps are unobserved time.':
      'Start reception to collect snapshots. History is local to this page and resets when tuning or receiver settings change.';
    panel.querySelector('[data-waterfall-floor-value]').textContent=this.floor+' dBFS';
    panel.querySelector('[data-waterfall-low]').textContent=this.floor+' dBFS';
    panel.querySelector('[data-waterfall-high]').textContent=(this.floor+70)+' dBFS';
    canvas.dataset.rows=String(this.rows.length);
    canvas.setAttribute('aria-label','Waterfall: '+label+(this.frequency?' around '+(this.frequency/1e6).toFixed(3)+' MHz':'')+'. '+this.rows.length+' snapshots, newest at top.');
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
