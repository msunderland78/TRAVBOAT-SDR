# Offline worker boundary

The foundation returns an unavailable job capability and empty job list. No worker
or decoder is installed. Future workers consume a durable API-leased queue, read
original captures without modifying them, and report bounded derived artifacts.
They receive no USB or Docker socket access. See the
[module workbook](../../docs/planning/module-workbook.md) for sensor/satellite/NAVTEX/fax gates.

Future NAVTEX text replay and HF fax image decoding use the same constrained
artifact boundary. Their placeholders do not install a decoder or start jobs;
module cards 12–13 retain separate software and RF acceptance gates.
