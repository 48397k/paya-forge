# PAYA FORGE AI STUDIO

A starter AI-to-Roblox-Studio builder.

## Files
- `PAYA_FORGE_AI.py`: desktop prompt app, AI request client, local bridge.
- `PayaForgeAI.plugin.lua`: Roblox Studio plugin that polls the local bridge and creates supported objects.

## Requirements
- Windows / Python 3.10+ (Tkinter is normally included).
- A compatible AI API endpoint and API key.
- Roblox Studio.

## Run
1. Run `python PAYA_FORGE_AI.py`.
2. Enter your AI API endpoint, model name, and API key.
   The default endpoint is OpenAI-compatible. If your provider uses another
   compatible endpoint, replace it.
3. Click **Start local bridge**.
4. Install `PayaForgeAI.plugin.lua` as a local Studio plugin:
   - In Roblox Studio, open the Plugins tab.
   - Use the plugin folder / local plugin workflow supported by your Studio version.
   - Save the Lua file as a `.lua` plugin file in the local Plugins folder.
5. In Studio, enable HTTP Requests in Game Settings / Security if prompted.
6. Open the PAYA FORGE AI plugin, click Connect.
7. Enter a prompt in the Python app and click Generate with AI.
8. The plugin will create the supported objects in Workspace.

## Supported actions in this starter
- Parts (block, ball, cylinder)
- Spawn locations
- Folders
- Basic Lighting clock time and brightness
- Point lights

## Important
- This is a starter builder, not a full Roblox Studio replacement.
- It does not generate or run arbitrary Luau scripts. This is intentional:
  arbitrary AI-generated scripts can damage projects or introduce unsafe behavior.
- Review the scene in Studio and use Undo if needed.
- The bridge listens only on `127.0.0.1` and uses a local token.
- The AI provider may charge for API usage. Keep your API key private.


UPDATED IN VERSION 1.1
- Default API endpoint: https://api.groq.com/openai/v1
- Default model: openai/gpt-oss-120b
- API requests now send User-Agent: PAYA-FORGE-AI/1.1 and Accept: application/json.
- If Cloudflare still returns HTTP 403 / error 1010, this header alone cannot override the provider security block; try another network or contact Groq support.
