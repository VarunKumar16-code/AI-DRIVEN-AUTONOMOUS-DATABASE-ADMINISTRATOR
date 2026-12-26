# AI-Driven DBA: Self-Tuning PostgreSQL with Deep Reinforcement Learning

A safety-first research prototype based on your synopsis: Dockerized PostgreSQL, synthetic analytical data, telemetry, a Gymnasium environment, PPO/DDPG training entry points, benchmarking, and a Streamlit dashboard.

**Important:** synopsis figures (38.6% lower latency and 2.45x throughput) are reference claims, not guaranteed results. Measure your own results before reporting them.

## Prerequisites
- Docker Desktop (Windows: WSL 2 backend enabled)
- Python 3.10 or 3.11 recommended
- VS Code (optional): install the Python and Docker extensions
- 4 GB+ free RAM recommended

## Windows PowerShell setup
1. Extract the ZIP and open `ai_dba_project` in VS Code.
2. Start Docker Desktop.
3. Run:
   ```powershell
   docker compose up -d
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   python -m scripts.init_db
   python -m scripts.benchmark --runs 5
   streamlit run dashboard/app.py
   ```
4. Train PPO:
   ```powershell
   python train.py --algo ppo --timesteps 5000
   ```
   Or DDPG:
   ```powershell
   python train.py --algo ddpg --timesteps 5000
   ```

## Project structure
- `docker-compose.yml` — PostgreSQL service
- `sql/schema.sql` — synthetic multi-table analytical data
- `ai_dba/db.py` — DB access, telemetry and bounded setting changes
- `ai_dba/env.py` — custom Gymnasium environment and reward
- `scripts/init_db.py` — schema/data initialization
- `scripts/benchmark.py` — JOIN latency benchmark
- `train.py` — PPO/DDPG training entry point
- `dashboard/app.py` — local metrics dashboard
- `artifacts/` — model and benchmark outputs

## Safety and limitations
Use only with the disposable local Docker database, never production. Actions are bounded and only a small allowlist of settings is applied at session scope. `shared_buffers` and `effective_cache_size` are startup/planner settings and are not hot-applied in this prototype; the system deliberately does not restart PostgreSQL automatically. Real DB training is noisy and can be slow. PPO is the recommended first run.
