-- PAYA FORGE AI - Roblox Studio Plugin
-- Install as a local plugin. Enable HTTP Requests in Studio settings.
local HttpService = game:GetService("HttpService")
local ChangeHistoryService = game:GetService("ChangeHistoryService")
local Lighting = game:GetService("Lighting")

local BASE = "http://127.0.0.1:8765"
local TOKEN = "PAYA_FORGE_LOCAL_2026"
local running = false

local toolbar = plugin:CreateToolbar("PAYA FORGE AI")
local button = toolbar:CreateButton("PayaForgeAI", "Open PAYA FORGE AI builder", "")
button.ClickableWhenViewportHidden = true

local widgetInfo = DockWidgetPluginGuiInfo.new(
    Enum.InitialDockState.Right, false, true, 330, 230, 280, 180
)
local widget = plugin:CreateDockWidgetPluginGui("PayaForgeAIWidget", widgetInfo)
widget.Title = "PAYA FORGE AI"

local frame = Instance.new("Frame")
frame.Size = UDim2.fromScale(1, 1)
frame.BackgroundColor3 = Color3.fromRGB(20, 24, 34)
frame.Parent = widget

local title = Instance.new("TextLabel")
title.Size = UDim2.new(1, -20, 0, 38)
title.Position = UDim2.fromOffset(10, 8)
title.BackgroundTransparency = 1
title.Text = "PAYA FORGE AI"
title.TextColor3 = Color3.fromRGB(140, 180, 255)
title.Font = Enum.Font.GothamBold
title.TextSize = 19
title.Parent = frame

local status = Instance.new("TextLabel")
status.Size = UDim2.new(1, -20, 0, 54)
status.Position = UDim2.fromOffset(10, 50)
status.BackgroundColor3 = Color3.fromRGB(30, 36, 50)
status.TextColor3 = Color3.fromRGB(225, 232, 245)
status.TextWrapped = true
status.Font = Enum.Font.Gotham
status.TextSize = 12
status.Text = "Start PAYA_FORGE_AI.py, then click Connect."
status.Parent = frame

local connect = Instance.new("TextButton")
connect.Size = UDim2.new(1, -20, 0, 38)
connect.Position = UDim2.fromOffset(10, 116)
connect.BackgroundColor3 = Color3.fromRGB(55, 105, 190)
connect.TextColor3 = Color3.new(1, 1, 1)
connect.Font = Enum.Font.GothamBold
connect.TextSize = 14
connect.Text = "Connect"
connect.Parent = frame

local function setStatus(message)
    status.Text = message
end

local function request(url, method, body)
    local options = {
        Url = url,
        Method = method,
        Headers = {
            ["X-Paya-Token"] = TOKEN,
            ["Content-Type"] = "application/json"
        }
    }
    if body then
        options.Body = HttpService:JSONEncode(body)
    end
    return HttpService:RequestAsync(options)
end

local function colorFromArray(values)
    return Color3.fromRGB(
        math.clamp(tonumber(values[1]) or 120, 0, 255),
        math.clamp(tonumber(values[2]) or 160, 0, 255),
        math.clamp(tonumber(values[3]) or 220, 0, 255)
    )
end

local function vectorFromArray(values)
    return Vector3.new(
        tonumber(values[1]) or 0,
        tonumber(values[2]) or 0,
        tonumber(values[3]) or 0
    )
end

local function makePart(action, parent)
    local part = Instance.new("Part")
    part.Name = tostring(action.name or "PayaPart")
    part.Size = vectorFromArray(action.size or {4, 1, 4})
    part.Position = vectorFromArray(action.position or {0, 5, 0})
    part.Color = colorFromArray(action.color or {120, 160, 220})
    part.Anchored = action.anchored ~= false
    part.TopSurface = Enum.SurfaceType.Smooth
    part.BottomSurface = Enum.SurfaceType.Smooth

    local material = tostring(action.material or "SmoothPlastic")
    local ok, enumMaterial = pcall(function()
        return Enum.Material[material]
    end)
    if ok and enumMaterial then
        part.Material = enumMaterial
    end

    local shape = tostring(action.shape or "Block")
    if shape == "Ball" then
        part.Shape = Enum.PartType.Ball
    elseif shape == "Cylinder" then
        part.Shape = Enum.PartType.Cylinder
    else
        part.Shape = Enum.PartType.Block
    end

    part.Parent = parent or workspace
    return part
end

local function applyPlan(plan)
    if type(plan) ~= "table" or type(plan.actions) ~= "table" then
        error("Invalid build plan received.")
    end

    local created = 0
    local folders = {}
    local currentParent = workspace
    local waypoint = ChangeHistoryService:TryBeginRecording("PAYA FORGE AI Build")
    local ok, err = pcall(function()
        for _, action in ipairs(plan.actions) do
            if type(action) == "table" then
                local kind = action.type
                if kind == "folder" then
                    local folder = Instance.new("Folder")
                    folder.Name = tostring(action.name or "PayaFolder")
                    folder.Parent = workspace
                    folders[folder.Name] = folder
                    currentParent = folder
                    created += 1

                elseif kind == "part" then
                    makePart(action, currentParent)
                    created += 1

                elseif kind == "spawn" then
                    local spawn = Instance.new("SpawnLocation")
                    spawn.Name = tostring(action.name or "PayaSpawn")
                    spawn.Size = Vector3.new(6, 1, 6)
                    spawn.Position = vectorFromArray(action.position or {0, 3, 0})
                    spawn.Anchored = true
                    spawn.Neutral = true
                    spawn.Parent = currentParent
                    created += 1

                elseif kind == "lighting" then
                    Lighting.ClockTime = math.clamp(tonumber(action.clockTime) or 14, 0, 24)
                    Lighting.Brightness = math.clamp(tonumber(action.brightness) or 2, 0, 10)

                elseif kind == "pointLight" then
                    local holder = Instance.new("Part")
                    holder.Name = tostring(action.name or "PayaLight")
                    holder.Size = Vector3.new(1, 1, 1)
                    holder.Position = vectorFromArray(action.position or {0, 8, 0})
                    holder.Anchored = true
                    holder.Transparency = 1
                    holder.CanCollide = false
                    holder.Parent = currentParent

                    local light = Instance.new("PointLight")
                    light.Color = colorFromArray(action.color or {255, 220, 150})
                    light.Range = math.clamp(tonumber(action.range) or 16, 0, 60)
                    light.Brightness = math.clamp(tonumber(action.brightness) or 1, 0, 10)
                    light.Parent = holder
                    created += 1
                end
            end
        end
    end)

    if waypoint then
        if ok then
            ChangeHistoryService:FinishRecording(waypoint, Enum.FinishRecordingOperation.Commit)
        else
            ChangeHistoryService:FinishRecording(waypoint, Enum.FinishRecordingOperation.Cancel)
        end
    end

    if not ok then
        error(err)
    end
    return created
end

local function poll()
    while running do
        local ok, response = pcall(function()
            return request(BASE .. "/next", "GET")
        end)

        if ok and response.Success then
            local decodedOk, data = pcall(function()
                return HttpService:JSONDecode(response.Body)
            end)
            if decodedOk and data.job then
                setStatus("Building in Workspace...")
                local buildOk, result = pcall(function()
                    return applyPlan(data.job)
                end)
                local report
                if buildOk then
                    report = {message = "Build complete. Created " .. tostring(result) .. " objects."}
                    setStatus(report.message)
                else
                    report = {message = "Build error: " .. tostring(result)}
                    setStatus(report.message)
                end
                pcall(function()
                    request(BASE .. "/result", "POST", report)
                end)
            else
                setStatus("Connected. Waiting for an AI build plan...")
            end
        else
            setStatus("Bridge unavailable. Is PAYA_FORGE_AI.py running?")
        end

        task.wait(2)
    end
end

button.Click:Connect(function()
    widget.Enabled = not widget.Enabled
end)

connect.MouseButton1Click:Connect(function()
    running = not running
    if running then
        connect.Text = "Disconnect"
        setStatus("Connecting to local PAYA bridge...")
        task.spawn(poll)
    else
        connect.Text = "Connect"
        setStatus("Disconnected.")
    end
end)
