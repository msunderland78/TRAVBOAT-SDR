# Browser interface

`templates/` contains the login, shared shell, SVG icon macros and eleven page
views. `static/` contains responsive CSS and small JavaScript navigation/state/
player modules. Assets are served locally; there are no CDN fonts, maps or scripts.

Keep the [picture guide](../docs/website-guide.md) and root README/AGENTS page
requirements intact. Marine VHF, Marine Weather and Aircraft Voice have live
receiver controls (`vhf.js`), the waterfall (`waterfall.js`) and the converter
readout and gain measurement (`gain.js`); the other eight pages are shells whose
RF controls remain disabled. Empty maps/spectra must never be presented
as measured data. Page changes preserve the shared audio element and do not tune
the receiver. Tests cover all eleven routes at desktop and phone widths.
