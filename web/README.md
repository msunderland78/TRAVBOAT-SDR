# Browser interface

`templates/` contains the login, shared shell, SVG icon macros and thirteen page
views. `static/` contains responsive CSS and small JavaScript navigation/state/
player modules. Assets are served locally; there are no CDN fonts, maps or scripts.

Keep the [picture guide](../docs/website-guide.md) and root README/AGENTS page
requirements intact. Marine VHF, Marine Weather and Aircraft Voice have live
receiver controls (`vhf.js`), the waterfall (`waterfall.js`) and the converter
readout and gain measurement (`gain.js`). Home shows receiver status; the other
nine pages are shells whose
RF controls remain disabled. NAVTEX (`/navtex`) and Weather Fax (`/weather-fax`)
share `marine-bulletins.html`, with distinct empty inbox/gallery layouts and no
radio configuration. Both are deployed in `marine-pages-20261212` (API 0.10.1). Empty
maps/spectra must never be presented
as measured data. Page changes preserve the shared audio element and do not tune
the receiver. Tests cover all thirteen routes at desktop and phone widths.
