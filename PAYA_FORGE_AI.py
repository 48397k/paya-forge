import json
import queue
import threading
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import tkinter as tk
from tkinter import ttk, messagebox

HOST = "127.0.0.1"
PORT = 8765
LOCAL_TOKEN = "PAYA_FORGE_LOCAL_2026"

SYSTEM_PROMPT = """
You are PAYA FORGE AI, a Roblox world-building planner.
Convert the user's request into a safe Roblox Studio build plan.
Return ONLY valid JSON, no markdown, with this exact shape:
{"summary":"short summary","actions":[ ... ]}
Allowed actions:
1) {"type":"part","name":"Name","position":[x,y,z],"size":[x,y,z],
    "color":[r,g,b],"material":"SmoothPlastic","anchored":true,
    "shape":"Block"}
2) {"type":"spawn","name":"Spawn","position":[x,y,z]}
3) {"type":"folder","name":"FolderName"}
4) {"type":"lighting","clockTime":14,"brightness":2}
5) {"type":"pointLight","name":"Lamp","position":[x,y,z],"color":[r,g,b],
    "range":16,"brightness":1}
Use only these actions. Do not generate scripts, remote events, network code,
admin systems, exploit code, or instructions to bypass Roblox security.
Use Roblox Material names such as SmoothPlastic, Concrete, Grass, Wood,
Metal, Neon, Brick, Slate, Sand, Asphalt, Glass.
Coordinates and sizes must be reasonable. Keep the plan to at most 120 actions.
For parts, make anchored true unless the object must move (but do not create
vehicles or physics systems in this starter version).
Colors are RGB values from 0 to 255.
"""

ALLOWED_MATERIALS = {
    "Plastic", "SmoothPlastic", "Concrete", "Grass", "Wood", "WoodPlanks",
    "Metal", "Neon", "Brick", "Slate", "Sand", "Asphalt", "Glass",
    "Rock", "Ice", "Marble", "Granite", "Cobblestone"
}

def clamp_number(value, low, high, default):
    try:
        n = float(value)
        if n != n or n in (float("inf"), float("-inf")):
            return default
        return max(low, min(high, n))
    except (TypeError, ValueError):
        return default

def vector(value, default, low=-2048, high=2048):
    if not isinstance(value, list) or len(value) != 3:
        value = default
    return [clamp_number(v, low, high, d) for v, d in zip(value, default)]

def clean_plan(data):
    if not isinstance(data, dict) or not isinstance(data.get("actions"), list):
        raise ValueError("AI response must contain an actions array.")
    cleaned = []
    for raw in data["actions"][:120]:
        if not isinstance(raw, dict):
            continue
        kind = raw.get("type")
        name = str(raw.get("name", "PayaObject"))[:48]
        if kind == "part":
            material = str(raw.get("material", "SmoothPlastic"))
            if material not in ALLOWED_MATERIALS:
                material = "SmoothPlastic"
            shape = raw.get("shape", "Block")
            if shape not in ("Block", "Ball", "Cylinder"):
                shape = "Block"
            cleaned.append({
                "type": "part", "name": name,
                "position": vector(raw.get("position"), [0, 5, 0]),
                "size": vector(raw.get("size"), [4, 1, 4], 0.2, 512),
                "color": vector(raw.get("color"), [120, 160, 220], 0, 255),
                "material": material,
                "anchored": bool(raw.get("anchored", True)),
                "shape": shape
            })
        elif kind == "spawn":
            cleaned.append({
                "type": "spawn", "name": name,
                "position": vector(raw.get("position"), [0, 3, 0])
            })
        elif kind == "folder":
            cleaned.append({"type": "folder", "name": name})
        elif kind == "lighting":
            cleaned.append({
                "type": "lighting",
                "clockTime": clamp_number(raw.get("clockTime"), 0, 24, 14),
                "brightness": clamp_number(raw.get("brightness"), 0, 10, 2)
            })
        elif kind == "pointLight":
            cleaned.append({
                "type": "pointLight", "name": name,
                "position": vector(raw.get("position"), [0, 8, 0]),
                "color": vector(raw.get("color"), [255, 220, 150], 0, 255),
                "range": clamp_number(raw.get("range"), 0, 60, 16),
                "brightness": clamp_number(raw.get("brightness"), 0, 10, 1)
            })
    if not cleaned:
        raise ValueError("AI returned no supported build actions.")
    return {"summary": str(data.get("summary", "Build plan ready"))[:300], "actions": cleaned}

jobs = queue.Queue()
results = queue.Queue()
server_thread = None
server = None

class BridgeHandler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/next":
            return self._send(404, {"error": "Not found"})
        if self.headers.get("X-Paya-Token") != LOCAL_TOKEN:
            return self._send(403, {"error": "Bad token"})
        try:
            job = jobs.get_nowait()
            self._send(200, {"job": job})
        except queue.Empty:
            self._send(200, {"job": None})

    def do_POST(self):
        if self.path != "/result":
            return self._send(404, {"error": "Not found"})
        if self.headers.get("X-Paya-Token") != LOCAL_TOKEN:
            return self._send(403, {"error": "Bad token"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            results.put(payload)
            self._send(200, {"ok": True})
        except Exception as exc:
            self._send(400, {"error": str(exc)})

    def log_message(self, *_):
        pass

def start_server():
    global server, server_thread
    if server:
        return
    server = ThreadingHTTPServer((HOST, PORT), BridgeHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

def stop_server():
    global server
    if server:
        server.shutdown()
        server.server_close()
        server = None

def ask_ai(endpoint, api_key, model, prompt):
    endpoint = endpoint.strip().rstrip("/")
    if not endpoint.endswith("/chat/completions"):
        endpoint += "/chat/completions"
    payload = {
        "model": model.strip(),
        "temperature": 0.3,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
    }
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": "Bearer " + api_key.strip(),
            # Identify the client clearly instead of urllib's generic default.
            "User-Agent": "PAYA-FORGE-AI/1.1"
        },
        method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        raise RuntimeError(f"AI API HTTP {exc.code}: {detail[:600]}")
    except Exception as exc:
        raise RuntimeError(f"Could not contact AI API: {exc}")
    try:
        content = result["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise RuntimeError("AI provider returned an unexpected response format. Check the selected model and API endpoint.")
    if isinstance(content, list):
        content = "".join(
            x.get("text", "") for x in content if isinstance(x, dict)
        )
    content = str(content).strip()
    # Models sometimes wrap JSON in Markdown fences or add a short sentence.
    if content.startswith("```"):
        content = content.split("\n", 1)[-1]
        if content.rstrip().endswith("```"):
            content = content.rstrip()[:-3].strip()
    decoder = json.JSONDecoder()
    parsed = None
    parse_error = None
    # Find the first complete JSON object, even if the model added text around it.
    for index, char in enumerate(content):
        if char == "{":
            try:
                candidate, _end = decoder.raw_decode(content[index:])
                if isinstance(candidate, dict):
                    parsed = candidate
                    break
            except json.JSONDecodeError as exc:
                parse_error = exc
    if parsed is None:
        excerpt = content[:500].replace("\n", " ")
        detail = f"JSON parse failed: {parse_error}" if parse_error else "No JSON object found in AI response."
        raise RuntimeError(
            detail + "\n\nThe model may have returned incomplete or non-JSON text. "
            "Try a shorter prompt or generate again.\n\nResponse preview: " + excerpt
        )
    return clean_plan(parsed)

class App:
    def __init__(self, root):
        self.root = root
        root.title("PAYA FORGE AI STUDIO")
        root.geometry("860x680")
        root.minsize(760, 600)
        root.configure(bg="#10131b")
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TLabel", background="#10131b", foreground="#e8edf7")
        self.style.configure("TButton", padding=8)
        self.style.configure("TEntry", padding=7)
        self.style.configure("TLabelframe", background="#10131b", foreground="#9bb7ff")
        self.style.configure("TLabelframe.Label", background="#10131b", foreground="#9bb7ff")
        self.build_ui()
        self.root.after(500, self.check_results)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def build_ui(self):
        header = tk.Label(self.root, text="PAYA FORGE AI STUDIO",
                          bg="#10131b", fg="#8fb5ff",
                          font=("Segoe UI", 22, "bold"))
        header.pack(anchor="w", padx=22, pady=(18, 2))
        tk.Label(self.root, text="Describe a Roblox world. AI plans it; the Studio plugin builds it.",
                 bg="#10131b", fg="#aab4c8", font=("Segoe UI", 10)).pack(anchor="w", padx=24, pady=(0, 14))

        settings = ttk.LabelFrame(self.root, text="AI connection")
        settings.pack(fill="x", padx=22, pady=6)
        self.endpoint = tk.StringVar(value="https://api.groq.com/openai/v1")
        self.model = tk.StringVar(value="openai/gpt-oss-120b")
        self.key = tk.StringVar()
        row1 = ttk.Frame(settings)
        row1.pack(fill="x", padx=10, pady=7)
        ttk.Label(row1, text="API endpoint").pack(side="left")
        ttk.Entry(row1, textvariable=self.endpoint).pack(side="left", fill="x", expand=True, padx=8)
        ttk.Label(row1, text="Model").pack(side="left")
        ttk.Entry(row1, textvariable=self.model, width=18).pack(side="left", padx=8)
        row2 = ttk.Frame(settings)
        row2.pack(fill="x", padx=10, pady=(0, 8))
        ttk.Label(row2, text="API key").pack(side="left")
        self.key_entry = ttk.Entry(row2, textvariable=self.key, show="*")
        self.key_entry.pack(side="left", fill="x", expand=True, padx=8)
        # Reliable clipboard shortcuts and a right-click menu for Windows.
        self.key_entry.bind("<Control-v>", self.paste_api_key)
        self.key_entry.bind("<Control-V>", self.paste_api_key)
        self.key_entry.bind("<Shift-Insert>", self.paste_api_key)
        self.key_entry.bind("<Button-3>", self.show_key_menu)

        prompt_frame = ttk.LabelFrame(self.root, text="Your game prompt")
        prompt_frame.pack(fill="both", expand=True, padx=22, pady=8)
        self.prompt = tk.Text(prompt_frame, height=9, bg="#171d2a", fg="#f0f4ff",
                              insertbackground="white", relief="flat",
                              font=("Segoe UI", 11), wrap="word")
        self.prompt.pack(fill="both", expand=True, padx=10, pady=10)
        self.prompt.insert("1.0", "Create a colorful low-poly city with roads, sidewalks, buildings, street lights, a central park and a player spawn.")

        buttons = ttk.Frame(self.root)
        buttons.pack(fill="x", padx=22, pady=6)
        self.generate_btn = ttk.Button(buttons, text="Generate with AI", command=self.generate)
        self.generate_btn.pack(side="left")
        ttk.Button(buttons, text="Start local bridge", command=self.start_bridge).pack(side="left", padx=8)
        ttk.Button(buttons, text="Copy plugin token", command=self.copy_token).pack(side="left")

        self.status = tk.StringVar(value="Ready. Start the bridge, install the Studio plugin, then generate.")
        ttk.Label(self.root, textvariable=self.status).pack(anchor="w", padx=24, pady=(8, 2))
        self.log = tk.Text(self.root, height=8, bg="#0b0e14", fg="#b9c9e8",
                           relief="flat", font=("Consolas", 9), state="disabled")
        self.log.pack(fill="x", padx=22, pady=(4, 16))

    def paste_api_key(self, event=None):
        try:
            value = self.root.clipboard_get()
            self.key_entry.insert(tk.INSERT, value)
        except tk.TclError:
            self.status.set("Clipboard is empty or unavailable.")
        return "break"

    def show_key_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Paste", command=self.paste_api_key)
        menu.add_command(label="Copy", command=lambda: self.key_entry.event_generate("<<Copy>>"))
        menu.add_command(label="Select all", command=lambda: self.key_entry.select_range(0, tk.END))
        menu.tk_popup(event.x_root, event.y_root)

    def write_log(self, message):
        self.log.configure(state="normal")
        self.log.insert("end", message + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def start_bridge(self):
        try:
            start_server()
            self.status.set(f"Bridge running at http://{HOST}:{PORT}")
            self.write_log("Local bridge started.")
        except OSError as exc:
            messagebox.showerror("Bridge error", str(exc))

    def copy_token(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(LOCAL_TOKEN)
        self.status.set("Plugin token copied.")

    def generate(self):
        prompt = self.prompt.get("1.0", "end").strip()
        if not prompt:
            messagebox.showwarning("Prompt required", "Write what game or map you want.")
            return
        if not self.key.get().strip():
            messagebox.showwarning("API key required", "Enter an API key for your AI provider.")
            return
        try:
            start_server()
        except OSError as exc:
            messagebox.showerror("Bridge error", str(exc))
            return
        self.generate_btn.configure(state="disabled")
        self.status.set("AI is creating a build plan...")
        self.write_log("Sending prompt to AI...")
        def worker():
            try:
                plan = ask_ai(self.endpoint.get(), self.key.get(), self.model.get(), prompt)
                jobs.put(plan)
                self.root.after(0, lambda: self.status.set(
                    f"Plan queued: {len(plan['actions'])} actions. Open the plugin in Studio."))
                self.root.after(0, lambda: self.write_log(
                    f"Queued {len(plan['actions'])} actions — {plan['summary']}"))
            except Exception as exc:
                self.root.after(0, lambda e=str(exc): messagebox.showerror("AI error", e))
                self.root.after(0, lambda: self.status.set("AI generation failed."))
            finally:
                self.root.after(0, lambda: self.generate_btn.configure(state="normal"))
        threading.Thread(target=worker, daemon=True).start()

    def check_results(self):
        try:
            while True:
                result = results.get_nowait()
                msg = result.get("message", "Plugin finished.")
                self.status.set(msg)
                self.write_log("Studio: " + msg)
        except queue.Empty:
            pass
        self.root.after(500, self.check_results)

    def close(self):
        stop_server()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
