-- FASTFOOD: monta o anuncio vertical (TikTok / Shorts / Reels) a partir da gravacao do OBS.
-- Rode em: Workspace > Scripts > FASTFOOD - Montar Anuncio 9x16
-- Cria o projeto "FASTFOOD - Anuncio", importa gravacao, narracao e efeitos,
-- corta as tomadas (gancho primeiro), poe textos e deixa a exportacao pronta.
local resolve = resolve or (Resolve and Resolve()) or (bmd and bmd.scriptapp("Resolve"))
if not resolve then print("FASTFOOD: sem acesso ao Resolve.") return end

local HOME = os.getenv("USERPROFILE")
local KIT = HOME .. "\\Documents\\Anuncios-Jogos\\FASTFOOD"
local CLIP = HOME .. "\\Videos\\Anuncios\\FASTFOOD\\Gravacoes\\2026-12-09_19-02-44.mp4"
local OUT = HOME .. "\\Videos\\Anuncios\\FASTFOOD\\Exportados"
local FPS = 60

-- Tomadas: inicio e fim (segundos da gravacao), texto na tela e fala da narracao
local CUTS = {
  { 65, 69, "PIZZA DE PARAQUEDAS?!", "fala01" },         -- gancho: o prato descendo de paraquedas
  { 4, 7, "RUA DOS SABORES", "fala02" },                -- drone no lobby
  { 40, 44, "SOLTE O PRATO!", "fala03" },               -- arco no salao
  { 51, 55.3, "ACERTE A MESA!", "fala04" },             -- mezanino
  { 76, 81, "NA HORA CERTA = ESTRELAS", "fala05" },     -- mesa
  { 94, 98, "MÍSSIL! ESCUDO!", "fala06" },              -- chef
  { 108, 113.5, "SUBA DE NÍVEL", "fala07" },            -- gameplay
  { 131, 139, "JOGUE COM OS AMIGOS!", "fala08" },       -- resultado + lobby (JOGAR)
}

local pm = resolve:GetProjectManager()
local base = "FASTFOOD - Anuncio"
local name, n = base, 2
local proj = pm:CreateProject(name)
while not proj and n <= 99 do
  name = base .. " " .. n
  n = n + 1
  proj = pm:CreateProject(name)
end
if not proj then print("FASTFOOD: nao consegui criar o projeto.") return end

proj:SetSetting("timelineFrameRate", tostring(FPS))
proj:SetSetting("timelinePlaybackFrameRate", tostring(FPS))
proj:SetSetting("timelineResolutionWidth", "1080")
proj:SetSetting("timelineResolutionHeight", "1920")
proj:SetSetting("timelineOutputResolutionWidth", "1080")
proj:SetSetting("timelineOutputResolutionHeight", "1920")
proj:SetSetting("imageResizeMode", "fill")

local mp = proj:GetMediaPool()
local function import(path)
  local got = mp:ImportMedia({ path })
  local it = got and got[1]
  if not it then print("FASTFOOD: nao importei " .. path) end
  return it
end
local function frames(it)
  return tonumber(it:GetClipProperty("Frames")) or FPS * 3
end

local video = import(CLIP)
if not video then return end
local whoosh = import(KIT .. "\\audio\\sfx\\whoosh.wav")
local pop = import(KIT .. "\\audio\\sfx\\pop.wav")

local tl = mp:CreateEmptyTimeline("FASTFOOD 9x16")
proj:SetCurrentTimeline(tl)
tl:AddTrack("audio", "mono")   -- A2 narracao
tl:AddTrack("audio", "mono")   -- A3 efeitos
local start = tl:GetStartFrame()

-- Video (V1 + audio do jogo em A1)
local infos, offsets, lens = {}, {}, {}
local pos = 0
for i, c in ipairs(CUTS) do
  local s, e = math.floor(c[1] * FPS), math.floor(c[2] * FPS)
  table.insert(infos, { mediaPoolItem = video, startFrame = s, endFrame = e - 1 })
  offsets[i], lens[i] = pos, e - s
  pos = pos + (e - s)
end
mp:AppendToTimeline(infos)

-- Narracao (A2), efeitos (A3) e marcadores
for i, c in ipairs(CUTS) do
  local at = start + offsets[i]
  local fala = import(KIT .. "\\audio\\narracao-v1-maria\\" .. c[4] .. ".wav")
  if fala then
    mp:AppendToTimeline({ { mediaPoolItem = fala, startFrame = 0, endFrame = frames(fala) - 1,
      mediaType = 2, trackIndex = 2, recordFrame = at + 6 } })
  end
  if whoosh and i > 1 then
    mp:AppendToTimeline({ { mediaPoolItem = whoosh, startFrame = 0, endFrame = frames(whoosh) - 1,
      mediaType = 2, trackIndex = 3, recordFrame = at - 12 } })
  end
  if pop then
    mp:AppendToTimeline({ { mediaPoolItem = pop, startFrame = 0, endFrame = frames(pop) - 1,
      mediaType = 2, trackIndex = 3, recordFrame = at + 30 } })
  end
  tl:AddMarker(offsets[i], "Yellow", "T" .. i, c[3], 1)
end

-- Textos (Text+), um por tomada
local function tc(f)
  local s = math.floor(f / FPS)
  return string.format("%02d:%02d:%02d:%02d", math.floor(s / 3600), math.floor(s / 60) % 60, s % 60, f % FPS)
end
-- Video preenchendo a tela vertical (16:9 -> 9:16, corte no centro)
local FILL = 1920 / (1080 * 1080 / 1920)
for _, it in ipairs(tl:GetItemListInTrack("video", 1) or {}) do
  it:SetProperty("ZoomX", FILL)
  it:SetProperty("ZoomY", FILL)
end

-- Textos em V2 (o Resolve so insere titulo na primeira trilha livre acima
-- do video). O titulo dura 5 s (padrao do Resolve) e o seguinte entra no meio
-- dele, partindo-o; por isso o texto so aparece pelo tempo da sua tomada
-- (tamanho 0 fora dela), com um "pop" de entrada (0 -> 0.125 -> 0.1).
tl:AddTrack("video")
local function lockAllBut(videoTrack)
  for v = 1, tl:GetTrackCount("video") do tl:SetTrackLock("video", v, v ~= videoTrack) end
  for a = 1, tl:GetTrackCount("audio") do tl:SetTrackLock("audio", a, true) end
end
local SIZE = 0.1
local placed = 0
for i, c in ipairs(CUTS) do
  local ok, err = pcall(function()
    lockAllBut(2)
    tl:SetCurrentTimecode(tc(start + offsets[i] + 24))
    local title = tl:InsertFusionTitleIntoTimeline("Text+")
    if not title then error("Text+ nao inserido") end
    local comp = title:GetFusionCompByIndex(1)
    local tool = comp and comp:FindToolByID("TextPlus")
    if not tool then error("sem TextPlus") end
    tool:SetInput("StyledText", c[3])
    tool:SetInput("Font", "Luckiest Guy")
    tool:SetInput("Style", "Regular")
    tool:SetInput("Center", { 0.5, 0.76 })
    tool:SetInput("Red1", 1); tool:SetInput("Green1", 0.84); tool:SetInput("Blue1", 0.18)
    tool:SetInput("Enabled2", 1)
    tool:SetInput("ElementShape2", 1)
    tool:SetInput("Thickness2", 0.16)
    tool:SetInput("Red2", 0.2); tool:SetInput("Green2", 0.08); tool:SetInput("Blue2", 0.04)
    local visible = lens[i] - 24 - 2
    local first = comp:GetAttrs().COMPN_GlobalStart or 0
    comp:Lock()
    tool.Size = comp:BezierSpline()
    tool.Size[first] = 0
    tool.Size[first + 6] = SIZE * 1.25
    tool.Size[first + 10] = SIZE
    tool.Size[first + visible - 1] = SIZE
    tool.Size[first + visible] = 0
    comp:Unlock()
    placed = placed + 1
  end)
  if not ok then print("FASTFOOD: texto '" .. c[3] .. "': " .. tostring(err)) end
end
for v = 1, tl:GetTrackCount("video") do tl:SetTrackLock("video", v, false) end
for a = 1, tl:GetTrackCount("audio") do tl:SetTrackLock("audio", a, false) end

-- Exportacao
pcall(function()
  proj:SetCurrentRenderFormatAndCodec("mp4", "H264")
  proj:SetRenderSettings({
    FormatWidth = 1080, FormatHeight = 1920, FrameRate = FPS,
    TargetDir = OUT, CustomName = "FASTFOOD_Anuncio_9x16",
    ExportVideo = true, ExportAudio = true,
  })
end)

pm:SaveProject()
resolve:OpenPage("edit")
print(string.format("FASTFOOD: projeto '%s', %d tomadas (%.1f s), %d textos.", name, #CUTS, pos / FPS, placed))
