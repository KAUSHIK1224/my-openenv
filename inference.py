import os
import sys
import time
import threading
import http.server
import socketserver
from huggingface_hub import InferenceClient

# 1. SETTINGS
MODEL_NAME = "meta-llama/Llama-3.2-3B-Instruct"
HF_TOKEN = os.getenv("HF_TOKEN")

# 2. ENVIRONMENT SETUP
sys.path.append(os.path.join(os.path.dirname(__file__), 'server'))
from email_triage_env_environment import EmailTriageEnvEnvironment

client = InferenceClient(model=MODEL_NAME, token=HF_TOKEN)

def run_inference(task_level):
    env = EmailTriageEnvEnvironment(task_level=task_level)
    print(f"[START] task={task_level} env=email_triage model={MODEL_NAME}")
    
    obs = env.reset()
    done = False
    steps = 0
    all_rewards = []
    
    while not done:
        steps += 1
        prompt = f"Categorize this email: '{obs['text']}'. Options: {', '.join(obs['options'])}. Reply with ONLY the exact category name."
        
        try:
            response = client.text_generation(prompt, max_new_tokens=10, temperature=0.1)
            action = response.strip().split('\n')[0].split('.')[0].strip()
            error = "null"
        except Exception as e:
            action = obs['options'][0] 
            error = str(e).replace(" ", "_")
            
        obs, reward, done, info = env.step(action)
        all_rewards.append(reward)
        print(f"[STEP] step={steps} action={action} reward={reward:.2f} done={str(done).lower()} error={error}")
        
    score = info["current_score"]
    rewards_str = ",".join([f"{r:.2f}" for r in all_rewards])
    success = score >= 0.8 
    print(f"[END] success={str(success).lower()} steps={steps} score={score:.2f} rewards={rewards_str}")

# THIS RUNS YOUR HACKATHON CODE IN THE BACKGROUND
def start_evaluation():
    time.sleep(3) # Wait 3 seconds to ensure HF turns Green first
    for level in ["easy", "medium", "hard"]:
        run_inference(level)

if __name__ == "__main__":
    # 1. Trigger your evaluation
    eval_thread = threading.Thread(target=start_evaluation, daemon=True)
    eval_thread.start()

    # 2. THIS IS WHAT FORCES HUGGING FACE TO TURN GREEN
    print("Opening Port 7860 to force 'Running' status...")
    class Handler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Space is RUNNING!")
            
    with socketserver.TCPServer(("0.0.0.0", 7860), Handler) as httpd:
        httpd.serve_forever()