# Future software tests

Add focused tests alongside working implementation, especially parameter
validation, receiver arbitration/cancellation, reconnect/stale state and bounded
decoder output. Use clearly labeled synthetic or permitted replay fixtures.
Large/raw recordings stay in ignored storage. The initialization has no runtime
test suite; `make check` runs the scaffold validator in `scripts/check.py`.
