-- Cria um projeto vertical (TikTok / Shorts / Reels) para os anuncios do Chaos Racing
-- Rode em: Workspace > Scripts > Chaos Racing - Novo Projeto 9x16
-- No Resolve 21 gratuito, Resolve() retorna nil; a variavel global "resolve" funciona
local resolve = resolve or (Resolve and Resolve()) or (bmd and bmd.scriptapp("Resolve"))
if not resolve then print("Chaos Racing: nao consegui acessar o Resolve pela API de scripts.") return end
local pm = resolve:GetProjectManager()

local base = "Chaos Racing - Anuncios"
local name, i = base, 2
local proj = pm:CreateProject(name)
while not proj and i <= 99 do
  name = base .. " " .. i
  i = i + 1
  proj = pm:CreateProject(name)
end
if not proj then print("Nao foi possivel criar o projeto.") return end

-- 1080x1920, 60 fps (precisa ser definido antes de criar a timeline)
proj:SetSetting("timelineFrameRate", "60")
proj:SetSetting("timelinePlaybackFrameRate", "60")
proj:SetSetting("timelineResolutionWidth", "1080")
proj:SetSetting("timelineResolutionHeight", "1920")
proj:SetSetting("timelineOutputResolutionWidth", "1080")
proj:SetSetting("timelineOutputResolutionHeight", "1920")
-- gameplay 16:9 entra preenchendo a tela vertical (zoom no centro); ajuste com Zoom/Posicao
proj:SetSetting("imageResizeMode", "fill")

-- Pastas do Media Pool
local mp = proj:GetMediaPool()
local root = mp:GetRootFolder()
local gameplay
for _, n in ipairs({ "01 Gameplay", "02 Musica e SFX", "03 Logos e Artes", "04 Legendas" }) do
  local f = mp:AddSubFolder(root, n)
  if n == "01 Gameplay" then gameplay = f end
end

-- Importa as gravacoes do OBS (pasta dedicada)
local videos = os.getenv("USERPROFILE") .. "\\Videos\\Anuncios\\Chaos-Racing\\Gravacoes"
if gameplay then
  mp:SetCurrentFolder(gameplay)
  local ok = pcall(function() mp:ImportMedia({ videos }) end)
  if not ok then print("Importe manualmente os videos de " .. videos) end
  mp:SetCurrentFolder(root)
end

local tl = mp:CreateEmptyTimeline("Anuncio 01 - 9x16")
if tl then proj:SetCurrentTimeline(tl) end

-- Preset de exportacao para redes sociais
pcall(function()
  proj:SetCurrentRenderFormatAndCodec("mp4", "H264")
  proj:SetRenderSettings({
    FormatWidth = 1080, FormatHeight = 1920, FrameRate = 60,
    TargetDir = os.getenv("USERPROFILE") .. "\\Videos\\Anuncios\\Chaos-Racing\\Exportados",
    CustomName = "ChaosRacing_Anuncio",
    ExportVideo = true, ExportAudio = true,
  })
  proj:SaveAsNewRenderPreset("Chaos Racing - TikTok 9x16")
end)

pm:SaveProject()
resolve:OpenPage("edit")
print("Projeto criado: " .. name .. " (1080x1920, 60 fps)")
