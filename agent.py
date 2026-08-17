import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

# Configure the Ollama API
OLLAMA_URL = os.environ.get("OLLAMA_API_URL", "http://localhost:11434/api/generate")
# Use the local Ollama model
MODEL_NAME = "llama3:latest" 

def analyze_and_defend_code(file_path, file_content):
    """
    Analyzes the code for cyber threats using local Ollama.
    If malicious, rewrites the code to be safe and returns a report.
    Returns: (is_malicious, malware_type, rewritten_code, report_summary)
    """

    prompt = f"""
    You are an expert AI Endpoint Defender system. Your job is to analyze the following code file to determine if it contains any malware, cyberattacks, or malicious behavior (e.g., unauthorized data exfiltration, destructive actions, backdoors, ransomware behavior, etc.).

    File Path: {file_path}

    Analyze the code.
    If it is SAFE and benign:
    Respond exactly with:
    STATUS: SAFE
    TYPE: None
    REPORT: The code appears safe and benign.
    CODE:
    [Maintain original code]

    If it is MALICIOUS:
    Respond exactly with:
    STATUS: MALICIOUS
    TYPE: [Provide a concise category of the malware, e.g., Remote Code Execution, Ransomware, Keylogger, Reverse Shell, Destructive Payload]
    REPORT: [Provide a brief summary of the threat detected and what was neutralized]
    CODE:
    [Provide the rewritten, neutralized code. Replace the malicious parts with safe operations or remove them entirely, adding comments explaining the neutralization.]

    --- Code to analyze ---
    {file_content}
    -----------------------
    """

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False
            },
            timeout=60 # Wait up to 60s for inference
        )
        response.raise_for_status()
        
        text = response.json().get("response", "")
        
        # Parse the response
        status_line = text.split('\\n')[0].strip()
        is_malicious = "MALICIOUS" in status_line
        
        # Extract type
        type_start = text.find("TYPE:")
        report_start = text.find("REPORT:")
        code_start = text.find("CODE:")
        
        if type_start != -1 and report_start != -1:
            malware_type = text[type_start+5:report_start].strip()
        else:
            malware_type = "Unknown or Unclassified Threat"
        
        if report_start != -1 and code_start != -1:
            report_summary = text[report_start+7:code_start].strip()
        else:
            report_summary = "Could not parse report."
            
        # Extract code
        if code_start != -1:
            code_content = text[code_start+5:].strip()
            # Remove markdown formatting if present
            if code_content.startswith("```python"):
                code_content = code_content[9:]
            elif code_content.startswith("```"):
                code_content = code_content[3:]
            if code_content.endswith("```"):
                code_content = code_content[:-3]
            code_content = code_content.strip()
        else:
            code_content = file_content # fallback to original
            
        return is_malicious, malware_type, code_content, report_summary

    except requests.exceptions.RequestException as e:
        print(f"Error communicating with Ollama: {e}")
        return False, file_content, f"Error analyzing file with Ollama: {e}"
    except Exception as e:
        print(f"Error during AI analysis: {e}")
        return False, file_content, f"Error analyzing file: {e}"

