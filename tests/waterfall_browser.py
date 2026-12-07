"""Offline browser regression of waterfall history; no receiver/network required.

Run: .venv/bin/python tests/waterfall_browser.py
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    template = (ROOT / 'web/templates/vhf.html').read_text()
    panel = '<article class="panel waterfall-panel">' + template.split(
        '<article class="panel waterfall-panel">', 1
    )[1].split('{% if not weather %}', 1)[0] + '</article>'
    with sync_playwright() as p:
        for name in ['chromium', 'firefox', 'webkit']:
            browser = getattr(p, name).launch()
            page = browser.new_page(viewport={'width': 1000, 'height': 900})
            page.set_content('<input id="vhf-ppm" value="0"><main>' + panel + '</main>')
            page.add_style_tag(content=(ROOT / 'web/static/app.css').read_text())
            page.add_script_tag(content=(ROOT / 'web/static/waterfall.js').read_text())
            result = page.evaluate('''() => {
                const check=(ok,why)=>{if(!ok)throw new Error(why);};
                const canvas=document.querySelector('#vhf-waterfall');
                let r={state:'receiving',boot_id:'replay',epoch:1,frequency_hz:119100000,
                    mode:'AM',rf_bandwidth_hz:8000,observed_at:100,samples_acquired:1,
                    metrics:{spectrum_dbfs:Array(129).fill(-100),
                    spectrum_start_offset_hz:-96000,spectrum_step_hz:1500}};
                const count=()=>Number(canvas.dataset.rows);
                renderWaterfall(r);check(count()===1,'first snapshot');
                renderWaterfall(r);check(count()===1,'duplicate rendering must not add time');
                renderWaterfall({...r,observed_at:100.5});
                check(count()===1,'same acquired samples must not add a row');
                r={...r,observed_at:101,samples_acquired:2,metrics:{...r.metrics,
                    spectrum_dbfs:r.metrics.spectrum_dbfs.map((v,i)=>i===68?-30:v)}};
                renderWaterfall(r);check(count()===2,'new snapshot');
                const pixel=(x,y)=>[...canvas.getContext('2d').getImageData(x,y,1,1).data];
                const signalX=Math.round(64+.625*(canvas.width-78));
                check(pixel(signalX,31)[0]>240,'new strong signal must be bright at +6 kHz');
                check(pixel(signalX,33)[0]<30,'older weak row must stay dark below');
                document.querySelector('[data-waterfall-pause]').click();
                r={...r,observed_at:102,samples_acquired:3};renderWaterfall(r);
                check(count()===2,'pause must freeze history');
                check(document.querySelector('[data-waterfall-status]').textContent.includes('Paused'),'pause label');
                document.querySelector('[data-waterfall-pause]').click();renderWaterfall(r);
                check(count()===3,'resume with a fresh snapshot');
                const span=document.querySelector('[data-waterfall-span]');span.value='96000';span.dispatchEvent(new Event('change'));
                check(count()===3,'zoom preserves history');
                const floor=document.querySelector('[data-waterfall-floor]');floor.value='-70';floor.dispatchEvent(new Event('input'));
                check(document.querySelector('[data-waterfall-low]').textContent==='-70 dBFS','color legend follows contrast');
                document.querySelector('[data-waterfall-clear]').click();renderWaterfall(r);
                check(count()===0,'clear must not immediately redraw old samples');
                r={...r,observed_at:103,samples_acquired:4};renderWaterfall(r);check(count()===1,'fresh row after clear');
                r={...r,observed_at:104,samples_acquired:5,epoch:2,frequency_hz:119850000};renderWaterfall(r);
                check(count()===1,'retune must not mix carriers');
                renderWaterfall({...r,state:'backend_stale',metrics:null,frequency_hz:null});
                check(count()===1,'stale state retains labeled history only');
                check(document.querySelector('[data-waterfall-status]').textContent.includes('History only'),'stale cannot appear live');
                r={...r,observed_at:225,samples_acquired:6};renderWaterfall(r);
                check(count()===1,'history expires at 120 seconds');
                document.querySelector('[data-waterfall-pause]').click();
                r={...r,observed_at:226,samples_acquired:7,epoch:3};renderWaterfall(r);
                check(count()===0,'settings changes also clear a paused history');
                document.querySelector('[data-waterfall-pause]').click();
                const fine=Array(2049).fill(-110);fine[1017]=-20;
                r={...r,task:'marine-weather',scan:null,frequency_hz:162550000,
                    observed_at:227,samples_acquired:8,epoch:4,
                    identity:{frequency_correction_ppm:0},metrics:{...r.metrics,
                    fine_spectrum_dbfs:fine,fine_spectrum_start_offset_hz:-24000,
                    fine_spectrum_step_hz:23.4375}};
                span.value='2500';span.dispatchEvent(new Event('change'));renderWaterfall(r);
                check(document.querySelector('#vhf-spectrum-caption').textContent.includes('23.44 Hz'),'real fine FFT spacing');
                document.querySelector('[data-spectrum-peak]').click();
                check(document.querySelector('[data-spectrum-marker]').textContent.includes('-164.1 Hz'),'offset marker');
                check(!document.querySelector('[data-spectrum-draft]').disabled,'strong weather marker enables draft');
                document.querySelector('[data-spectrum-draft]').click();
                check(document.querySelector('#vhf-ppm').value==='1','negative offset needs positive PPM');
                check(r.identity.frequency_correction_ppm===0,'draft does not apply correction');
                span.value='96000';span.dispatchEvent(new Event('change'));
                check(count()===1,'wide and fine zoom preserve history');
                span.value='1000';span.dispatchEvent(new Event('change'));
                check(document.querySelector('#vhf-spectrum-caption').textContent.includes('±1 kHz'),'spectrum shares narrow zoom');
                renderWaterfall({...r,task:'aircraft-voice'});
                check(document.querySelector('[data-spectrum-draft]').disabled,'calibration draft requires weather reference');
                return {history:true,signal_colors:true,local_controls:true,stale:true,fine_zoom_and_ppm_draft:true};
            }''')
            page.set_viewport_size({'width': 390, 'height': 844})
            assert page.evaluate('() => document.documentElement.scrollWidth<=innerWidth')
            print(name, result, '390px layout passed', flush=True)
            browser.close()


if __name__ == '__main__':
    main()
