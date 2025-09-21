Smart COD Prototype – How to Run

1) Create and activate venv (inside prototype)

```bash
cd /Users/abhishek/Desktop/Meesho/prototype
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2) Start API
```bash
source .venv/bin/activate
python3 -m uvicorn app:app --host 127.0.0.1 --port 8000
```

3) Start Dashboard (new terminal)
```bash
cd /Users/abhishek/Desktop/Meesho/prototype
source .venv/bin/activate
python3 dashboard.py
# Visit http://127.0.0.1:8088
```

4) Open Demo UI
- Easiest: open `index.html` in your browser, or
```bash
python3 -m http.server 8080
# Visit http://127.0.0.1:8080/index.html
```

Notes
- API endpoints: POST /risk-score, POST /address/normalize, POST /pod/initiate
- Metrics: POST /metrics/event, GET /metrics/kpis


