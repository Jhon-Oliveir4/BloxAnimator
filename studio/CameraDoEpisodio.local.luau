-- Câmera do episódio na visão do jogador (Play). Fica em StarterPlayer.StarterPlayerScripts.CameraDoEpisodio.
--
-- Por que existe: no Run (F8) o Studio desenha por cima do jogo o contorno azul do que está sob o mouse e outros
-- sinais do editor. As referências são gravadas na visão do jogador, sem nada disso. Em Play, o diretor roda no
-- servidor e põe a câmera de cada plano nos atributos BloxCameraCF e BloxCameraFOV do workspace; este script copia
-- esses atributos para a câmera do jogador a cada quadro e esconde toda a interface (menus, chat, cursor).
-- Sem episódio no atributo BloxEpisodio, não faz nada.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")

local nome = workspace:GetAttribute("BloxEpisodio")
if typeof(nome) ~= "string" or nome == "" then
	return
end

local camera = workspace.CurrentCamera
camera.CameraType = Enum.CameraType.Scriptable
UserInputService.MouseIconEnabled = false

-- interface do Roblox escondida (o SetCore pode falhar no começo: tenta de novo por alguns segundos)
task.spawn(function()
	for _ = 1, 40 do
		local ok = pcall(function()
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, false)
			StarterGui:SetCore("TopbarEnabled", false)
		end)
		if ok then
			break
		end
		task.wait(0.25)
	end
end)

-- nenhuma tela do jogo aparece na gravação
local jogador = Players.LocalPlayer
local telas = jogador:WaitForChild("PlayerGui", 10)
if telas then
	for _, g in telas:GetChildren() do
		if g:IsA("ScreenGui") then
			g.Enabled = false
		end
	end
end

-- Roupas remontadas antes da cena. Às vezes o Roblox falha ao montar a textura de roupa de um personagem R6 e ele
-- aparece todo cinza, sem roupa e sem rosto (aconteceu com o Bubba). Tirar a camisa e a calça por um instante e
-- devolver faz o Roblox montar de novo, já com as imagens carregadas. Só muda a cópia deste jogador; o servidor
-- e a cena não são tocados. Dá tempo porque o episódio espera BloxEsperarAntes segundos antes da claquete.
task.spawn(function()
	local elenco = workspace:WaitForChild("BloxAnimator_Elenco", 20)
	if not elenco then
		return
	end
	local roupas, imagens = {}, {}
	for _, d in elenco:GetDescendants() do
		if d:IsA("Shirt") or d:IsA("Pants") then
			table.insert(roupas, { roupa = d, dono = d.Parent })
			table.insert(imagens, d)
		elseif d:IsA("Decal") then
			table.insert(imagens, d)
		end
	end
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync(imagens)
	end)
	for _, r in roupas do
		r.roupa.Parent = nil
	end
	task.wait(1)
	for _, r in roupas do
		r.roupa.Parent = r.dono
	end
end)

RunService:BindToRenderStep("BloxCameraDoEpisodio", Enum.RenderPriority.Camera.Value + 1, function()
	local cf = workspace:GetAttribute("BloxCameraCF")
	local fov = workspace:GetAttribute("BloxCameraFOV")
	camera.CameraType = Enum.CameraType.Scriptable
	if typeof(cf) == "CFrame" then
		camera.CFrame = cf
	end
	if typeof(fov) == "number" then
		camera.FieldOfView = fov
	end
end)
