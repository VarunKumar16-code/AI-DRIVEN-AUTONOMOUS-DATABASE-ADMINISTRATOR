import gymnasium as gym
from gymnasium import spaces
import numpy as np
from .db import connection, read_telemetry, run_join_query, apply_safe_action

class PostgresEnv(gym.Env):
    """Gymnasium environment connected to a disposable local PostgreSQL instance."""
    metadata = {"render_modes": []}

    def __init__(self, max_steps=30):
        super().__init__()
        self.max_steps, self.step_count = max_steps, 0
        self.action_space = spaces.Box(-1.0, 1.0, shape=(4,), dtype=np.float32)
        self.observation_space = spaces.Box(0.0, 1.0, shape=(8,), dtype=np.float32)
        self.baseline_latency, self.last_latency = None, 0.0
        self.last_action = np.zeros(4, dtype=np.float32)

    def _measure(self):
        with connection() as conn:
            return run_join_query(conn)

    def _observe(self):
        with connection() as conn:
            m = read_telemetry(conn, self.last_latency)
        values = [min(1,max(0,m["cache_hit_ratio"])),
                  min(1,(m.get("blks_read") or 0)/1_000_000),
                  min(1,(m.get("blks_hit") or 0)/10_000_000),
                  min(1,(m.get("xact_commit") or 0)/1_000_000),
                  min(1,(m.get("active_queries") or 0)/100),
                  min(1,(m.get("waiting_locks") or 0)/20),
                  min(1,self.last_latency/10),
                  min(1,float(np.mean(np.abs(self.last_action))))]
        return np.asarray(values, dtype=np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.step_count, self.last_latency = 0, 0.0
        self.last_action = np.zeros(4, dtype=np.float32)
        self.baseline_latency = self._measure()
        return self._observe(), {"baseline_latency": self.baseline_latency}

    def step(self, action):
        self.step_count += 1
        action = np.clip(np.asarray(action,dtype=np.float32), -1, 1)
        applied = apply_safe_action(action)
        latency = self._measure()
        self.last_latency, self.last_action = latency, action
        baseline = max(self.baseline_latency or latency, 1e-6)
        reward = float((baseline-latency)/baseline - 0.02*np.mean(np.square(action)))
        obs = self._observe()
        return obs, reward, False, self.step_count >= self.max_steps, {"latency_seconds":latency,"reward":reward,"applied":applied}

    def close(self):
        pass
