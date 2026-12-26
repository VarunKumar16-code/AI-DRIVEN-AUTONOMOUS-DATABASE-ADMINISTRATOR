import argparse
from pathlib import Path
from stable_baselines3 import PPO, DDPG
from stable_baselines3.common.monitor import Monitor
from ai_dba.env import PostgresEnv

def main():
    p=argparse.ArgumentParser(); p.add_argument("--algo",choices=["ppo","ddpg"],default="ppo"); p.add_argument("--timesteps",type=int,default=5000); a=p.parse_args()
    Path("artifacts").mkdir(exist_ok=True)
    env=Monitor(PostgresEnv(max_steps=30),filename=f"artifacts/{a.algo}_monitor.csv")
    model=PPO("MlpPolicy",env,verbose=1,n_steps=128,batch_size=64) if a.algo=="ppo" else DDPG("MlpPolicy",env,verbose=1,buffer_size=5000,learning_starts=100)
    model.learn(total_timesteps=a.timesteps); model.save(f"artifacts/{a.algo}_postgres_agent"); env.close()
    print(f"Saved artifacts/{a.algo}_postgres_agent.zip")
if __name__=="__main__": main()
