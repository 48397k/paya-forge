# ⚒️ PAYA FORGE AI STUDIO

### Your Imagination. Our AI. Your Roblox World.

\<p align="center">
&#x20; \<strong>🚀 Build Roblox experiences with the power of Artificial Intelligence.\</strong>
\</p>

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/PAYA-FORGE_AI-8B5CF6?style=for-the-badge&logo=roblox&logoColor=white](https://img.shields.io/badge/PAYA-FORGE_AI-8B5CF6?style=for-the-badge\&logo=roblox\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge\&logo=windows\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/Roblox-Studio-00A2FF?style=for-the-badge](https://img.shields.io/badge/Roblox-Studio-00A2FF?style=for-the-badge)" />
\</p>

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/AI-Powered-FF6B6B?style=flat-square](https://img.shields.io/badge/AI-Powered-FF6B6B?style=flat-square)" />
&#x20; \<img src="[https://img.shields.io/badge/Status-Development-FFA500?style=flat-square](https://img.shields.io/badge/Status-Development-FFA500?style=flat-square)" />
&#x20; \<img src="[https://img.shields.io/badge/License-MIT-green?style=flat-square](https://img.shields.io/badge/License-MIT-green?style=flat-square)" />
\</p>

---

## 🌌 01. ABOUT THE PROJECT

**PAYA FORGE AI STUDIO** is an AI-powered Roblox creation assistant designed to transform your ideas into Roblox Studio building instructions.

Simply describe the experience you want to create. The AI processes your prompt and generates structured building actions that the PAYA FORGE plugin can execute inside Roblox Studio.

No need to manually create every basic object.

Your creativity becomes the blueprint.

### ✨ The Vision

- 🤖 AI-assisted Roblox creation
- 🧱 Automated object generation
- 🎮 Faster game prototyping
- 🛠️ Roblox Studio integration
- ⚡ A simple and modern workflow

---

## 🧬 02. HOW IT WORKS

```text
       YOUR IDEA
           |
           v
   PAYA FORGE AI STUDIO
           |
           v
      AI PROCESSING
           |
           v
    STRUCTURED ACTIONS
           |
           v
   LOCAL PYTHON BRIDGE
           |
           v
   ROBLOX STUDIO PLUGIN
           |
           v
     YOUR ROBLOX WORLD
```

### 🔄 Creation Pipeline

1. Write your game idea.
2. Connect your AI provider.
3. Generate the building instructions.
4. Open Roblox Studio.
5. Run the PAYA FORGE plugin.
6. Watch the generated objects appear in your workspace.

---

## 🚀 03. FEATURES

| Feature            | Description                           |
| ------------------ | ------------------------------------- |
| 🤖 AI Generation   | Generate Roblox building instructions |
| 🧱 Part Creation   | Create basic Roblox parts             |
| 📁 Folder Creation | Organize generated objects            |
| 🌍 Spawn Creation  | Create player spawn locations         |
| 💡 Lighting        | Configure basic lighting              |
| 🔌 Studio Plugin   | Connect to Roblox Studio              |
| 🌐 Local Bridge    | Communicate through localhost         |
| 🧠 AI Providers    | OpenAI-compatible API support         |

*Features depend on the current implementation and supported AI actions.*

---

## 🖥️ 04. SYSTEM REQUIREMENTS

- Windows 10 or Windows 11
- Python 3.x (for source execution)
- Roblox Studio
- Internet connection for cloud AI APIs
- An API key from a supported provider
- PAYA FORGE AI Studio plugin

---

## 📦 05. INSTALLATION

### Option A — Windows EXE

1. Download the latest PAYA FORGE AI release.
2. Extract the downloaded archive.
3. Run `PAYA_FORGE_AI.exe`.
4. Enter your API configuration.
5. Start generating!

### Option B — Python Source

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/PAYA-FORGE-AI.git
```

Enter the project folder:

```bash
cd PAYA-FORGE-AI
```

Install the dependencies:

```bash
python -m pip install requests
```

Run the application:

```bash
python PAYA_FORGE_AI.py
```

---

## 🔌 06. ROBLOX STUDIO PLUGIN

PAYA FORGE AI uses a dedicated Roblox Studio plugin.

### Installation

1. Find `PayaForgeAI.plugin.lua`.
2. Press `Win + R`.
3. Enter:

```text
%LOCALAPPDATA%\Roblox\Plugins
```

4. If the folder does not exist, create it.
5. Copy the plugin file into that folder.
6. Restart Roblox Studio.
7. Open the Plugins tab.

### Important

The Python application must be running while the plugin communicates with its local bridge.

---

## 🧠 07. AI CONFIGURATION

PAYA FORGE AI supports OpenAI-compatible API endpoints.

Example configuration using Groq:

**Endpoint**

```text
https://api.groq.com/openai/v1
```

**Model**

```text
openai/gpt-oss-120b
```

**API Key**

Get your personal API key from:

[https://console.groq.com/keys](https://console.groq.com/keys)

> ⚠️ API availability, model names, pricing and usage limits are controlled by the provider and may change.

---

## 🛡️ 08. SECURITY

Security matters.

- Never publish your private API key.
- Do not share your API credentials.
- Keep the local bridge restricted to localhost.
- Do not expose the local bridge to public networks.
- Review generated actions before executing them.
- Only install plugins from sources you trust.

---

## 🏗️ 09. PROJECT STRUCTURE

```text
PAYA-FORGE-AI/
│
├── PAYA_FORGE_AI.py
├── PayaForgeAI.plugin.lua
├── README.md
├── LICENSE
├── requirements.txt
│
├── assets/
│   ├── logo.png
│   └── screenshot.png
│
└── dist/
    └── PAYA_FORGE_AI.exe
```

---

## 🗺️ 10. ROADMAP

- [x] Initial Python desktop application
- [x] Local communication bridge
- [x] Roblox Studio plugin prototype
- [x] Basic building actions
- [x] AI API integration
- [ ] Advanced terrain generation
- [ ] More Roblox object types
- [ ] Advanced lighting controls
- [ ] Better AI error recovery
- [ ] Project templates
- [ ] Advanced building workflows

*Roadmap items are planned goals, not promises of existing functionality.*

---

## 🤝 11. CONTRIBUTING

Contributions are welcome!

You can help by:

- Reporting bugs
- Suggesting features
- Improving documentation
- Submitting pull requests
- Testing new releases

Please describe your changes clearly when submitting a pull request.

---

## 📜 12. LICENSE

This project is distributed under the MIT License.

See the `LICENSE` file for details.

---

## 💜 13. THE CREATOR

\<p align="center">   \<strong>PAYA DEVELOPMENT\</strong> \</p>

\<p align="center">   Designed and developed with creativity, technology and ambition. \</p>

\<p align="center">   ⚒️ BUILD THE IMPOSSIBLE.   \<br/>   🚀 CREATE WITHOUT LIMITS.   \<br/>   🌌 WELCOME TO PAYA FORGE. \</p>

---

\<p align="center">
&#x20; \<strong>PAYA FORGE AI STUDIO\</strong>
&#x20; \<br/>
&#x20; \<sub>Turn ideas into worlds.\</sub>
\</p>
