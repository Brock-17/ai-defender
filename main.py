import os
import sys
# Create .env file implicitly if needed
from dotenv import load_dotenv
from monitor import start_monitoring

def setup_directories():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    dirs = {
        'downloads': os.path.join(base_dir, 'downloads'),
        'quarantine': os.path.join(base_dir, 'quarantine'),
        'reports': os.path.join(base_dir, 'reports')
    }
    
    for name, path in dirs.items():
        if not os.path.exists(path):
            os.makedirs(path)
            print(f"[*] Created directory: {path}")
            
    return dirs['downloads'], dirs['quarantine'], dirs['reports']

def main():
    print("====================================")
    print("      AI ENDPOINT DEFENDER LOGIC    ")
    print("====================================")
    
    load_dotenv()
    
    if not os.environ.get("GEMINI_API_KEY"):
        print("[!] WARNING: GEMINI_API_KEY environment variable is not set.")
        print("[!] Please set it in a .env file to enable AI analysis.")
        print("[!] Create a .env file in this directory with: GEMINI_API_KEY=your_key")
        
    down_dir, quaran_dir, rep_dir = setup_directories()
    
    print("\nSystem Initialized.")
    print(f"1. Put malicious scripts in: {down_dir}")
    print(f"2. Read the incident reports in: {rep_dir}")
    print("------------------------------------")
    
    start_monitoring(down_dir, quaran_dir, rep_dir)

if __name__ == "__main__":
    main()
