# Injector preparation (not calibrated)

Do not launch pressure generators on the development laptop or shared systems.
Target-only candidate mechanisms: sham sleep, stress-ng CPU workers, stress-ng pipe/yield for scheduler pressure, guarded resident-memory stressor, fio direct I/O on a dedicated regular scratch file on the DB device. Never use a raw block device or database file. Before enabling injectors, establish dedicated systemd slices, resource caps, free-space checks, timeout/cleanup, target authorization, and client baseline. Calibrate symptom bands and record injector-side verification. No class labels are established by these commands alone. No executable pressure injector is provided yet.
