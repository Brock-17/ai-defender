import time
import os
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from agent import analyze_and_defend_code
from reporter import generate_incident_report

class DownloadFolderHandler(FileSystemEventHandler):
    def __init__(self, downloads_dir, quarantine_dir, reports_dir):
        self.downloads_dir = downloads_dir
        self.quarantine_dir = quarantine_dir
        self.reports_dir = reports_dir
        # Keep track of recently processed file modification times to avoid loops
        self.processed_files = {}

    def on_modified(self, event):
        if not event.is_directory:
            self._process_file(event.src_path)
            
    def _process_file(self, file_path):
        filename = os.path.basename(file_path)
        
        # Only process python files for this demo, or text files
        if not (filename.endswith('.py') or filename.endswith('.txt') or filename.endswith('.bat') or filename.endswith('.sh')):
            return

        # Simple debounce to prevent processing the same file repeatedly in a short burst
        current_time = time.time()
        if filename in self.processed_files:
            if current_time - self.processed_files[filename] < 3: # Ignore if processed in last 3 seconds
                return
                
        self.processed_files[filename] = current_time

        # Sleep slightly to ensure the file is fully written by the OS before reading
        time.sleep(0.5)

        print(f"\n[*] New file activity detected: {filename}. Scanning...")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            if not content.strip():
                return
                
            # Perform AI Analysis
            is_malicious, malware_type, safe_code, report_summary = analyze_and_defend_code(file_path, content)
            
            if is_malicious:
                print(f"[!] THREAT DETECTED in {filename}!")
                print(f"[*] Neutralizing threat and rewriting code...")
                
                # Copy original to quarantine
                quarantine_path = os.path.join(self.quarantine_dir, f"quarantine_{filename}")
                shutil.copy2(file_path, quarantine_path)
                
                # Update our debounce timer BEFORE writing, so we ignore our own write event
                self.processed_files[filename] = time.time() + 5 
                
                # Overwrite original with safe code
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(safe_code)
                    
                # Generate report
                generate_incident_report(self.reports_dir, filename, malware_type, report_summary, content, safe_code)
                print("[+] Neutralization complete. File is now safe.")
            else:
                print(f"[✓] {filename} is safe.")
                
        except Exception as e:
            print(f"[-] Error processing file {filename}: {e}")


def start_monitoring(downloads_dir, quarantine_dir, reports_dir):
    event_handler = DownloadFolderHandler(downloads_dir, quarantine_dir, reports_dir)
    observer = Observer()
    observer.schedule(event_handler, downloads_dir, recursive=False)
    observer.start()
    print(f"[*] Started monitoring '{downloads_dir}' for new files...")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n[*] Stopping monitor...")
    observer.join()
