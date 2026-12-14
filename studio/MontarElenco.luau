--!strict
-- MontarElenco: monta o elenco R6 da família Blitz e o kit de rostos que o Diretor usa.
-- Roda no Studio (modo Edit), pela barra de comando ou pelo MCP:
--   require(game.ServerStorage.BloxAnimator.MontarElenco).Montar()
-- O que cria (contrato do Diretor, studio/Diretor.luau):
--   workspace.BloxAnimator_Elenco.<Personagem>        Model R6 com Humanoid, decal "face" na cabeça
--   ServerStorage.BloxAnimator_Rostos.<Personagem>.<CODIGO>  Decal de cada rosto do kit (docs/02, seção 3)
-- Roupas, cabelos e acessórios vêm do catálogo da Roblox pelo HumanoidDescription (não trazem scripts;
-- mesmo assim, todo script que aparecer no modelo é apagado). Rostos são decals gratuitos da Creator Store,
-- no traço desenhado dos canais de referência. Os números abaixo são os IDs dos decals (não das imagens):
-- InsertService:LoadAsset resolve a imagem de cada um.
-- Escolhas de 14/12/2026, aprovadas pelo dono na folha de elenco. Regras de figurino: nada de renda,
-- short curto ou roupa da moda (animação infantil); cabelo feito para a cabeça clássica do R6.

local Players = game:GetService("Players")
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local M = {}

local CODIGOS = { "NEUTRO", "FELIZ", "PLANO", "CHOQUE", "BRAVO", "CHORO", "SUSPEITA", "DERROTA", "DORMINDO", "ÉPICO" }

type Ajuste = { cf: CFrame, escalaMalha: number? }
type Ficha = {
	pele: Color3,
	camisa: number?,
	calca: number?,
	cabelo: string?,
	rosto: string?, -- FaceAccessory (bigode etc.)
	chapeu: string?,
	pescoco: string?,
	escala: number?,
	-- Acessório (pelo começo do nome) -> CFrame do Handle em relação à cabeça, medido no Studio.
	ajustes: { [string]: Ajuste }?,
	kit: { [string]: number },
}

local ELENCO: { [string]: Ficha } = {
	Bubba = {
		pele = Color3.fromRGB(240, 196, 150),
		camisa = 10218561818, -- camisa xadrez aberta com camiseta mostarda
		calca = 8046599603, -- jeans
		cabelo = "62234425", -- Brown Hair (Roblox, cabeça clássica)
		rosto = "126561494387981", -- bigode largo
		ajustes = {
			-- bigode 20% menor e 0,1 acima, para não tapar a boca dos rostos
			["Accessory (Mustache"] = { cf = CFrame.new(0, -0.1217, -0.6314), escalaMalha = 0.8 },
		},
		kit = {
			NEUTRO = 12817163959, FELIZ = 91946485901180, PLANO = 89232013227961, CHOQUE = 130866264158761,
			BRAVO = 96458444455697, CHORO = 131739839712735, SUSPEITA = 7584153616, DERROTA = 86539337044756,
			DORMINDO = 4804719682, ["ÉPICO"] = 136044020392823,
		},
	},
	Ruby = {
		pele = Color3.fromRGB(214, 160, 120),
		camisa = 7370581643, -- blusa vermelha com avental
		calca = 73839899443166, -- saia longa marrom
		cabelo = "122853266255475", -- coque alto
		chapeu = "14411074457", -- lápis (vai espetado no coque)
		ajustes = {
			-- coque 0,12 acima: a franja cobria os olhos dos rostos
			["Accessory (Slick Top Knot Bun"] = { cf = CFrame.new(0, 0.8023, 0.0456) },
			["Oversized Creative Head Pencil"] = {
				cf = CFrame.new(0, 1.32, 0.15, -0.183, -0.183, 0.9659, 0.683, 0.683, 0.2588, -0.7071, 0.7071, 0),
				escalaMalha = 0.75,
			},
		},
		kit = {
			NEUTRO = 89278022110354, FELIZ = 120284866782266, PLANO = 89232013227961, CHOQUE = 14565179104,
			BRAVO = 79544139141077, CHORO = 85534093246829, SUSPEITA = 138748327873351, DERROTA = 91094892517876,
			DORMINDO = 4804719682, ["ÉPICO"] = 7043804370,
		},
	},
	Snuffles = {
		pele = Color3.fromRGB(196, 134, 72), -- caramelo
		chapeu = "4753240114", -- orelhas de cachorro
		pescoco = "123287953420591", -- bandana vermelha
		escala = 0.6,
		-- kit de um mesmo autor: focinho desenhado com 10 expressões
		kit = {
			NEUTRO = 4863858973, FELIZ = 4863858092, PLANO = 4863916474, CHOQUE = 4864450961,
			BRAVO = 4864526022, CHORO = 4863918449, SUSPEITA = 4864485803, DERROTA = 4864597394,
			DORMINDO = 4868223013, ["ÉPICO"] = 4864253544,
		},
	},
}

local cacheImagem: { [number]: string } = {}

local function imagemDoDecal(id: number): string
	if cacheImagem[id] then
		return cacheImagem[id]
	end
	local modelo = InsertService:LoadAsset(id)
	local decal = modelo:FindFirstChildWhichIsA("Decal", true)
	assert(decal, "decal " .. id .. " sem imagem")
	cacheImagem[id] = decal.Texture
	modelo:Destroy()
	return decal.Texture
end

local function pasta(pai: Instance, nome: string): Instance
	local p = pai:FindFirstChild(nome)
	if not p then
		p = Instance.new("Folder")
		p.Name = nome
		p.Parent = pai
	end
	return p :: Instance
end

local function ajustar(modelo: Model, ajustes: { [string]: Ajuste })
	local cabeca = modelo:FindFirstChild("Head") :: BasePart
	for _, acessorio in modelo:GetChildren() do
		if not acessorio:IsA("Accessory") then
			continue
		end
		for prefixo, a in ajustes do
			if string.sub(acessorio.Name, 1, #prefixo) ~= prefixo then
				continue
			end
			local alca = acessorio:FindFirstChild("Handle") :: BasePart
			local malha = alca:FindFirstChildOfClass("SpecialMesh")
			if malha and a.escalaMalha then
				malha.Scale *= a.escalaMalha
			end
			local solda = alca:FindFirstChildOfClass("Weld")
			if solda then
				local alvo = cabeca.CFrame * a.cf
				if solda.Part1 == alca then
					solda.C0 = (solda.Part0 :: BasePart).CFrame:ToObjectSpace(alvo)
					solda.C1 = CFrame.new()
				else
					solda.C0 = CFrame.new()
					solda.C1 = (solda.Part1 :: BasePart).CFrame:ToObjectSpace(alvo)
				end
			end
		end
	end
end

local function montarRostos(nome: string, ficha: Ficha)
	local destino = pasta(pasta(ServerStorage, "BloxAnimator_Rostos"), nome)
	for _, codigo in CODIGOS do
		local id = ficha.kit[codigo]
		local d = destino:FindFirstChild(codigo) :: Decal?
		if not d then
			d = Instance.new("Decal")
			assert(d)
			d.Name = codigo
			d.Parent = destino
		end
		assert(d)
		d.Face = Enum.NormalId.Front
		d.Texture = imagemDoDecal(id)
		d:SetAttribute("DecalId", id)
	end
end

local function montarAtor(nome: string, ficha: Ficha, onde: CFrame): Model
	local desc = Instance.new("HumanoidDescription")
	desc.HeadColor, desc.TorsoColor = ficha.pele, ficha.pele
	desc.LeftArmColor, desc.RightArmColor = ficha.pele, ficha.pele
	desc.LeftLegColor, desc.RightLegColor = ficha.pele, ficha.pele
	desc.Shirt = ficha.camisa or 0
	desc.Pants = ficha.calca or 0
	desc.HairAccessory = ficha.cabelo or ""
	desc.FaceAccessory = ficha.rosto or ""
	desc.HatAccessory = ficha.chapeu or ""
	desc.NeckAccessory = ficha.pescoco or ""
	desc.Face = 0
	local modelo = Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R6)
	modelo.Name = nome
	for _, s in modelo:GetDescendants() do
		if s:IsA("LuaSourceContainer") then
			s:Destroy()
		end
	end
	local cabeca = modelo:FindFirstChild("Head") :: BasePart
	for _, x in cabeca:GetChildren() do
		if x:IsA("Decal") then
			x:Destroy()
		end
	end
	local rosto = Instance.new("Decal")
	rosto.Name = "face"
	rosto.Face = Enum.NormalId.Front
	rosto.Texture = imagemDoDecal(ficha.kit.NEUTRO)
	rosto.Parent = cabeca
	local raiz = modelo:FindFirstChild("HumanoidRootPart") :: BasePart
	raiz.Anchored = true
	-- O modelo nasce com PrimaryPart = Head; o plugin do Cautioned pede a raiz para exportar o rig R6.
	modelo.PrimaryPart = raiz
	if ficha.escala then
		modelo:ScaleTo(ficha.escala)
	end
	-- O pivô desses modelos fica 1,5 stud abaixo da raiz: posiciona pela raiz, que é o que o Diretor usa.
	raiz.CFrame = onde + Vector3.new(0, 3 * modelo:GetScale(), 0)
	return modelo
end

-- Monta (ou refaz) o elenco e os rostos. Os atores ficam lado a lado na sala; o Diretor os leva para as marcas.
function M.Montar()
	local elenco = pasta(workspace, "BloxAnimator_Elenco")
	local x = -8
	for _, nome in { "Bubba", "Ruby", "Snuffles" } do
		local ficha = ELENCO[nome]
		montarRostos(nome, ficha)
		local antigo = elenco:FindFirstChild(nome)
		if antigo then
			antigo:Destroy()
		end
		local chao = Vector3.new(x, 0, -7)
		local ator = montarAtor(nome, ficha, CFrame.lookAt(chao, chao + Vector3.new(0, 0, 1)))
		ator.Parent = elenco
		-- Só depois de entrar no workspace: o Humanoid refaz as soldas dos acessórios ao receber o modelo.
		if ficha.ajustes then
			ajustar(ator, ficha.ajustes)
		end
		x += 3
	end
end

return M
