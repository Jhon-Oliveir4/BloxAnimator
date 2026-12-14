--!strict
-- Claquete: cobre a câmera com um quadro todo branco por alguns quadros, no começo de cada tomada.
--
-- Para que serve (docs/05-camera-efeitos-e-gravacao.md, seção 3):
--   1. O retângulo branco mostra exatamente onde está a área do jogo na gravação do OBS. O script
--      montagem/conferir_gravacao.py usa esse retângulo como recorte, então as barras do Studio
--      nunca entram no vídeo e ninguém precisa medir recorte à mão.
--   2. O primeiro quadro branco é o tempo zero do episódio: o som da montagem se alinha por ele.
--
-- Funciona no Play e no Run do Studio, porque é uma peça no mundo, não uma tela de jogador.
-- O branco vem de um SurfaceGui sem influência da luz: sai branco puro mesmo com Bloom e ColorCorrection.
--
-- NINGUÉM RODOU ISTO NO STUDIO AINDA: é o ponto de partida do piloto. Usado pelo studio/Diretor.luau.

local RunService = game:GetService("RunService")

local Claquete = {}

local DISTANCIA = 0.5 -- studs na frente da câmera
local QUADROS = 6 -- 0,1 s a 60 quadros por segundo

-- Cobre a câmera, espera "quadros" quadros (padrão 6) e some. Devolve o os.clock() do primeiro quadro branco.
-- O diretor usa 6 quadros nas claquetes de começo e de fim e 3 no clarão do teste de sincronia (EP000).
function Claquete.Bater(camera: Camera?, quadros: number?): number
	local cam = camera or workspace.CurrentCamera
	assert(cam, "Claquete: sem câmera")

	-- Tamanho do quadro que cobre a visão inteira, com folga de 3 vezes.
	local altura = 2 * DISTANCIA * math.tan(math.rad(cam.FieldOfView) / 2)
	local proporcao = cam.ViewportSize.X / math.max(cam.ViewportSize.Y, 1)
	local tamanho = Vector3.new(altura * proporcao * 3, altura * 3, 0.05)

	local peca = Instance.new("Part")
	peca.Name = "Claquete"
	peca.Anchored = true
	peca.CanCollide = false
	peca.CanQuery = false
	peca.CanTouch = false
	peca.CastShadow = false
	peca.Size = tamanho
	peca.Color = Color3.new(1, 1, 1)
	peca.Material = Enum.Material.SmoothPlastic

	local tela = Instance.new("SurfaceGui")
	tela.Face = Enum.NormalId.Back -- a face +Z, a que fica virada para a câmera
	tela.LightInfluence = 0
	tela.Brightness = 1
	tela.AlwaysOnTop = true
	tela.Parent = peca

	local branco = Instance.new("Frame")
	branco.Size = UDim2.fromScale(1, 1)
	branco.BackgroundColor3 = Color3.new(1, 1, 1)
	branco.BorderSizePixel = 0
	branco.Parent = tela

	local function seguir()
		peca.CFrame = cam.CFrame * CFrame.new(0, 0, -DISTANCIA)
	end
	seguir()
	peca.Parent = workspace

	local inicio = os.clock()
	for _ = 1, quadros or QUADROS do
		RunService.Heartbeat:Wait()
		seguir()
	end
	peca:Destroy()
	return inicio
end

return Claquete
