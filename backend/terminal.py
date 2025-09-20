import os
import platform
import psutil   # system monitoring
import subprocess
from flask import Flask, request, jsonify

app = Flask(__name__)

# --- Basic command executor ---
def run_command(command):
    try:
        # Built-in commands mapping
        if command.startswith("cd "):
            path = command[3:].strip()
            os.chdir(path)
            return f"Changed directory to {os.getcwd()}"
        elif command == "pwd":
            return os.getcwd()
        elif command == "ls":
            return "\n".join(os.listdir())
        elif command.startswith("mkdir "):
            folder = command.split(" ", 1)[1]
            os.makedirs(folder, exist_ok=True)
            return f"Folder '{folder}' created."
        elif command.startswith("rm "):
            target = command.split(" ", 1)[1]
            if os.path.isdir(target):
                os.rmdir(target)
                return f"Folder '{target}' removed."
            elif os.path.isfile(target):
                os.remove(target)
                return f"File '{target}' removed."
            else:
                return f"No such file or directory: {target}"
        elif command == "cpu":
            return f"CPU Usage: {psutil.cpu_percent()}%"
        elif command == "memory":
            mem = psutil.virtual_memory()
            return f"Memory Usage: {mem.percent}% ({mem.used // (1024**2)} MB used)"
        elif command == "process":
            processes = [p.info for p in psutil.process_iter(['pid', 'name'])][:10]
            return str(processes)
        else:
            # Run as shell command
            result = subprocess.check_output(command, shell=True, stderr=subprocess.STDOUT, text=True)
            return result
    except Exception as e:
        return str(e)

@app.route("/execute", methods=["POST"])
def execute():
    data = request.json
    command = data.get("command")
    output = run_command(command)
    return jsonify({"output": output})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
