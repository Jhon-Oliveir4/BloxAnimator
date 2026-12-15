-- Roda um episódio quando o Studio entra em Run (F8) ou Play.
-- Fica em ServerScriptService.RodarEpisodio. Escolha o episódio no atributo "BloxEpisodio" do workspace
-- (por exemplo "EP000"); vazio = não faz nada, e o place pode ser usado normalmente.
-- Pelo MCP, o Claude põe o atributo, dá Run e lê as linhas "BLOX|" da Saída (docs/08, seção 9).

local ServerStorage = game:GetService("ServerStorage")

local nome = workspace:GetAttribute("BloxEpisodio")
if typeof(nome) ~= "string" or nome == "" then
	return
end

-- em Play, o jogador entra sem personagem: só a câmera do episódio (StarterPlayerScripts.CameraDoEpisodio)
local Players = game:GetService("Players")
Players.CharacterAutoLoads = false
for _, p in Players:GetPlayers() do
	if p.Character then
		p.Character:Destroy()
	end
end

local pasta = ServerStorage:WaitForChild("BloxAnimator", 10)
local episodios = ServerStorage:WaitForChild("BloxAnimator_Episodios", 10)
assert(pasta and pasta:FindFirstChild("Diretor"), "RodarEpisodio: falta ServerStorage.BloxAnimator.Diretor")
assert(episodios and episodios:FindFirstChild(nome), "RodarEpisodio: falta o episódio " .. nome)

local Diretor = require(pasta.Diretor)
local ep = require(episodios[nome])

if #Diretor.Conferir(ep) > 0 and not workspace:GetAttribute("BloxGravarMesmoComFaltas") then
	warn("RodarEpisodio: o episódio tem faltas (veja acima); nada foi rodado.")
	return
end

-- câmera e atores já no 1º plano durante a espera: a gravação nunca mostra o place vazio (fundo verde)
Diretor.Preparar(ep)

-- o Studio termina de carregar texturas e luz antes da claquete; o atributo "BloxEsperarAntes" (segundos) dá tempo
-- para o Claude ligar a gravação de ensaio pelo MCP
local espera = workspace:GetAttribute("BloxEsperarAntes")
task.wait(typeof(espera) == "number" and espera or 1.5)

-- BloxGravarCena = true: anota a cena para a renderização quadro a quadro (studio/GravadorCena.luau), sem gravar a tela
local parar = nil
if workspace:GetAttribute("BloxGravarCena") and pasta:FindFirstChild("GravadorCena") then
	parar = require(pasta.GravadorCena).Iniciar(nome)
end
Diretor.Rodar(ep)
if parar then
	parar()
end
