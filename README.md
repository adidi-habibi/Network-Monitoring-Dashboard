# NetWatch Pro
A local Flask and SQLite network monitoring portfolio prototype. Demo mode uses six fixed simulated devices; local mode runs a real ICMP ping against localhost only. No network discovery or external scanning is performed.

## Features
- Availability and latency classification (warning at 100 ms or above)
- Illustrative topology, current alerts, recent latency bars and CSV history
- Persistent SQLite readings and manual checks; display refresh every 60 seconds

## Windows setup
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000. Click Run check to record readings. Local ping requires the operating system ping command. ICMP failure does not establish that a service is down. This is a local demo, not a production monitoring service. No background polling or device editing is implemented.
## Application Screenshots

### Network Operations Dashboard
![Dashboard](screenshots/dashboard.png)

### Real ICMP Monitoring
![Local Monitoring](screenshots/local-monitoring.png)