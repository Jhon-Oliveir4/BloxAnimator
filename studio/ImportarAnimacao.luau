--!nonstrict
-- Cria uma KeyframeSequence a partir do JSON que o animacoes/blender/exportar_para_studio.py grava.
-- Faz o mesmo que o "Import Animation" do plugin do Cautioned, sem precisar clicar (o JSON pode vir colado na
-- barra de comando do Studio ou pelo MCP).
--
-- Onde fica no place: ServerStorage.BloxAnimator.ImportarAnimacao
-- Uso:  require(game.ServerStorage.BloxAnimator.ImportarAnimacao).Importar(textoJson)
-- Resultado: ServerStorage.BloxAnimator_Animacoes.<nome> (substitui a de mesmo nome).
--
-- O R6 do Roblox: HumanoidRootPart > Torso > Head, Left Arm, Right Arm, Left Leg, Right Leg.

local HttpService = game:GetService("HttpService")
local ServerStorage = game:GetService("ServerStorage")

local ImportarAnimacao = {}

local PAI = {
	Torso = "HumanoidRootPart",
	Head = "Torso",
	["Left Arm"] = "Torso",
	["Right Arm"] = "Torso",
	["Left Leg"] = "Torso",
	["Right Leg"] = "Torso",
}

local function enumDe(tipo, nome, padrao)
	local ok, v = pcall(function()
		return tipo[nome]
	end)
	return ok and v or padrao
end

function ImportarAnimacao.Importar(texto)
	local dados = HttpService:JSONDecode(texto)
	assert(type(dados.nome) == "string" and type(dados.kfs) == "table", "JSON sem nome ou sem quadros-chave")
	local ks = Instance.new("KeyframeSequence")
	ks.Name = dados.nome
	ks.Loop = dados.laco == true
	ks.Priority = Enum.AnimationPriority.Action
	for _, k in dados.kfs do
		local kf = Instance.new("Keyframe")
		kf.Time = k.t
		local poses = {}
		local raiz = Instance.new("Pose")
		raiz.Name = "HumanoidRootPart"
		raiz.Weight = 0
		raiz.Parent = kf
		poses.HumanoidRootPart = raiz
		-- o Torso primeiro, porque as outras peças ficam dentro dele
		local ordem = { "Torso", "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }
		for _, parte in ordem do
			local v = k.kf[parte]
			if v then
				local p = Instance.new("Pose")
				p.Name = parte
				p.CFrame = CFrame.new(table.unpack(v[1]))
				p.EasingStyle = enumDe(Enum.PoseEasingStyle, v[2], Enum.PoseEasingStyle.Linear)
				p.EasingDirection = enumDe(Enum.PoseEasingDirection, v[3], Enum.PoseEasingDirection.Out)
				p.Weight = 1
				poses[parte] = p
			end
		end
		for _, parte in ordem do
			local p = poses[parte]
			if p then
				p.Parent = poses[PAI[parte]] or raiz
			end
		end
		kf.Parent = ks
	end
	local pasta = ServerStorage:FindFirstChild("BloxAnimator_Animacoes")
	if not pasta then
		pasta = Instance.new("Folder")
		pasta.Name = "BloxAnimator_Animacoes"
		pasta.Parent = ServerStorage
	end
	local antiga = pasta:FindFirstChild(dados.nome)
	if antiga then
		antiga:Destroy()
	end
	ks.Parent = pasta
	return ks, #dados.kfs
end

return ImportarAnimacao
