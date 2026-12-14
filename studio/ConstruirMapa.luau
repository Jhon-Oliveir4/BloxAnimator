-- BloxAnimator: constrói o mapa de animação no Roblox Studio.
-- Guia: docs/07-mapa-de-animacao.md
--
-- Como rodar (com o place aberto no Studio, sem dar Play):
--   * ModuleScript "ConstruirMapa" em ServerStorage e, na Command Bar:
--       require(game.ServerStorage.ConstruirMapa).Construir()
--   * ou, para um teste rápido, colar este arquivo inteiro na Command Bar e apertar Enter.
--
-- O que faz:
--   * Por código, só blocos e chão (regra do projeto): pisos, paredes com janelas de vidro e molduras, rodapés,
--     telhado de duas águas, calçadas, rua, ilha flutuante e estúdio de fundo infinito.
--   * Os objetos são modelos 3D DE VERDADE, prontos da loja do Roblox, colocados sozinhos (M.Mobiliar), na mesma
--     forma do rea-devtest (Server/World/PropLibrary.luau). De onde vem cada objeto, nesta ordem:
--       1. O modelo que você escolheu na Toolbox e guardou em ServerStorage.BloxAnimator_Modelos.<Tipo>
--          (um Model, ou uma pasta com vários: usados em rodízio). Atributos opcionais no modelo:
--          "Giro" (graus, se ele aparecer de costas) e "ManterTamanho" (true = não redimensionar).
--       2. Um modelo publicado pela CONTA ROBLOX (criador id 1), carregado pelo número. Os números são os mesmos
--          já conferidos para o rea-devtest (06/12/2026) e o Chaos Racing (09/12/2026).
--       3. Se nenhum dos dois existir, fica o "lugar": uma caixa azul transparente do tamanho certo, com o
--          atributo "Loja" (o que buscar na Toolbox) e "Tipo" (o nome da pasta em BloxAnimator_Modelos).
--     Cada modelo é limpo antes de entrar: sem scripts, sons, luzes ou peças que mexem; tudo ancorado; sem neon.
--     O modelo é aumentado ou encolhido, sem deformar, até caber na caixa do seu lugar.
--   * Bairro: casa dos Tuti com 2 andares, quintal, rua com postes, árvores e carros, prédios ao longe.
--   * Escola: sala de aula com lousa, corredor, refeitório e pátio.
--   * Mundo da imaginação: ilha flutuante com árvores, pedras, flores, tochas e poço.
--   * Estúdio de fundo infinito (fundo curvo, sem canto), para closes e reações.
--   * Bastidor: onde o avatar nasce no Play, longe das cenas.
--   * Marcas de câmera ("Camera_*") e de ator ("Ator_*"), invisíveis, para o diretor de cena.
--   * Luz: a base aprovada no rea-devtest (nem fraca, nem estourada), 5 climas, luzes da casa, postes e tochas
--     que acendem e apagam com o clima.
--
-- Rodar de novo reconstrói só a pasta "BloxAnimator_Mapa". A pasta "BloxAnimator_Moveis" (o que você colocar à mão)
-- nunca é apagada.
--
-- NINGUÉM RODOU ISTO NO STUDIO AINDA: medidas, cores e a frente de cada modelo são o ponto de partida.

local Lighting = game:GetService("Lighting")
local ChangeHistoryService = game:GetService("ChangeHistoryService")
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local M = {}

local PASTA_MAPA = "BloxAnimator_Mapa"
local PASTA_MOVEIS = "BloxAnimator_Moveis" -- o que você colocar à mão: nunca é apagada
local PASTA_MODELOS = "BloxAnimator_Modelos" -- ServerStorage: modelos que você escolheu na Toolbox, um por tipo
local PASTA_CACHE = "BloxAnimator_Cache" -- ServerStorage: pacotes da loja já baixados (não precisa baixar de novo)
local MAX_PECAS = 300 -- modelo com mais peças que isso é recusado (fica pesado para gravar liso)

-- Onde fica cada cenário (centro), em studs. Afastados para um não aparecer no fundo do outro.
local ORIGEM = {
	Bairro = Vector3.new(0, 0, 0),
	Escola = Vector3.new(220, 0, 0),
	Imaginacao = Vector3.new(440, 0, 0),
	Estudio = Vector3.new(-220, 0, 0),
	Bastidor = Vector3.new(-480, 0, 0),
}

local ANDAR = 12 -- altura do pé-direito
local PORTA = { 0, 8 } -- base e topo do vão de porta
local JANELA = { 4, 9 } -- base e topo do vão de janela
local CALCADA = 0.4 -- altura do topo da calçada

local MAT = Enum.Material
local function rgb(r, g, b)
	return Color3.fromRGB(r, g, b)
end

local COR = {
	fachada = rgb(236, 214, 180),
	sala = rgb(240, 226, 200),
	cozinha = rgb(205, 232, 215),
	hall = rgb(228, 220, 238),
	quartoPipo = rgb(215, 235, 190),
	quartoKika = rgb(190, 215, 225),
	piso_madeira = rgb(160, 118, 84),
	piso_cozinha = rgb(228, 228, 222),
	carpete = rgb(176, 196, 214),
	laje = rgb(214, 210, 204),
	teto = rgb(245, 242, 236),
	moldura = rgb(246, 244, 238),
	rodape = rgb(232, 226, 216),
	vidro = rgb(190, 222, 240),
	telha = rgb(170, 88, 70),
	cumeeira = rgb(130, 66, 54),
	grama = rgb(110, 160, 82),
	terra = rgb(120, 92, 66),
	calcada = rgb(200, 198, 192),
	guia = rgb(176, 174, 168),
	asfalto = rgb(58, 60, 64),
	faixa = rgb(235, 235, 228),
	cerca = rgb(196, 160, 118),
	escola = rgb(238, 232, 210),
	escola_dentro = rgb(240, 240, 232),
	lousa = rgb(46, 84, 62),
	patio = rgb(190, 186, 178),
	quadra = rgb(86, 132, 170),
	pedra = rgb(120, 112, 128),
	pedra_escura = rgb(92, 84, 104),
	grama_magica = rgb(120, 190, 120),
	fundo = rgb(232, 232, 232),
	lugar = rgb(90, 160, 255),
}

---------------------------------------------------------------------------
-- Catálogo dos objetos da loja
---------------------------------------------------------------------------

-- "Synty City Pack": pacote publicado pela conta Roblox (criador id 1), grátis, sem scripts. Todas as peças têm o
-- mesmo estilo e a mesma textura, então o bairro fica com cara de um lugar só. Nomes e tamanhos conferidos para o
-- rea-devtest em 06/12/2026 (rea-devtest/src/ServerScriptService/Server/World/PropLibrary.luau).
local SYNTY = 6933556508

-- pe: onde o tronco toca o chão, a partir do meio da copa (as árvores do pacote são tortinhas).
local function synty(nome, peX, peZ)
	return { asset = SYNTY, nome = nome, pe = peX and Vector3.new(peX, 0, peZ or 0) or nil }
end
-- Modelo inteiro de um número (os modelos clássicos da conta Roblox, conferidos para o Chaos Racing em 09/12/2026).
local function modelo(asset)
	return { asset = asset }
end

-- loja: o que buscar na Toolbox se quiser trocar. fontes: modelos da conta Roblox. procura: palavras que o
-- construtor procura nos nomes das peças dos pacotes já carregados, para os tipos sem modelo conferido.
-- sombra = false: objeto distante, não faz sombra (mais leve).
local OBJETOS = {
	-- Bairro e escola (Synty City Pack)
	Arvore = { loja = "tree", fontes = { synty("SM_Env_Tree_03", -0.94, 0.33), synty("SM_Env_Tree_01", -1.49, 1.02), synty("SM_Env_Tree_02", -1.32, 0.25) } },
	Poste = { loja = "street light", fontes = { synty("SM_Prop_LightPole_Base_02") } },
	Banco = { loja = "park bench", fontes = { synty("SM_Prop_ParkBench_01") } },
	Lixeira = { loja = "trash bin", fontes = { synty("SM_Prop_Trashbin_01") } },
	SacoLixo = { loja = "trash bag", fontes = { synty("SM_Prop_TrashBag_01") } },
	Hidrante = { loja = "fire hydrant", fontes = { synty("SM_Prop_Hydrant_01") } },
	CaixaCorreio = { loja = "mailbox", fontes = { synty("SM_Prop_Mailbox_01") } },
	Vaso = { loja = "potted plant", fontes = { synty("SM_Prop_PotPlant_02") } },
	Arbusto = { loja = "bush", fontes = { synty("SM_Prop_PotPlant_01") } },
	Floreira = { loja = "planter", fontes = { synty("SM_Prop_Planter_02"), synty("SM_Prop_Planter_01") } },
	FloreiraJanela = { loja = "window planter", fontes = { synty("SM_Prop_PlanterWindow_01"), synty("SM_Prop_PlanterWindow_02") } },
	GuardaSol = { loja = "patio umbrella", fontes = { synty("SM_Prop_Umbrella_01") } },
	MesaCafe = { loja = "cafe table", fontes = { synty("SM_Prop_ShopInterior_Table_01") } },
	CadeiraCafe = { loja = "cafe chair", fontes = { synty("SM_Prop_ShopInterior_Chair_01") } },
	CaixaPapelao = { loja = "cardboard box", fontes = { synty("SM_Prop_CardboardBox_03"), synty("SM_Prop_CardboardBox_01") } },
	Carro = { loja = "car", fontes = { synty("SM_Veh_Car_Sedan_01"), synty("SM_Veh_Car_Small_01"), synty("SM_Veh_Car_Medium_01") } },
	Van = { loja = "van", fontes = { synty("SM_Veh_Car_Van_01") } },
	Predio = {
		loja = "building",
		sombra = false,
		fontes = {
			synty("SM_Bld_OfficeOld_Small_01"),
			synty("SM_Bld_OfficeOld_Large"),
			synty("SM_Bld_OfficeSquare_01"),
			synty("SM_Bld_OfficeRound_01"),
			synty("SM_Bld_OfficeOld_Small_02"),
			synty("SM_Bld_OfficeOld_Large_02"),
			synty("SM_Bld_OfficeSquare_03"),
			synty("SM_Bld_OfficeRound_03"),
		},
	},

	-- Mundo da imaginação (modelos clássicos da conta Roblox)
	ArvoreClassica = { loja = "tree", fontes = { modelo(56449188), modelo(56449099), modelo(56449156) } }, -- Tree - Large, Autumn Tree - Large, Tree - Medium
	Pedra = { loja = "boulder", fontes = { modelo(235668581) } }, -- Boulder
	Flores = { loja = "flowers", fontes = { modelo(56448980) } }, -- Flowers
	Tocha = { loja = "torch", fontes = { modelo(56447717) } }, -- Torch
	Poco = { loja = "well", fontes = { modelo(56447829) } }, -- Well

	-- Sem modelo da conta Roblox conferido: escolha na Toolbox e guarde em ServerStorage.BloxAnimator_Modelos.<Tipo>.
	Sofa = { loja = "sofa", procura = { "sofa", "couch" } },
	TV = { loja = "tv stand", procura = { "tv", "television", "tvstand" } },
	Tapete = { loja = "rug", procura = { "rug" } },
	Roteador = { loja = "router", procura = { "router" } },
	Geladeira = { loja = "fridge", procura = { "fridge", "refrigerator" } },
	Fogao = { loja = "stove", procura = { "stove", "oven", "cooker" } },
	MesaJantar = { loja = "dining table", procura = { "diningtable" } },
	Cama = { loja = "bed", procura = { "bed" } },
	Escrivaninha = { loja = "desk computer", procura = { "desk" } },
	MesaProfessor = { loja = "teacher desk", procura = { "teacherdesk" } },
	Carteira = { loja = "school desk", procura = { "schooldesk" } },
	Armarios = { loja = "school lockers", procura = { "locker", "lockers" } },
	CestaBasquete = { loja = "basketball hoop", procura = { "hoop", "basketballhoop" } },
	CasinhaCachorro = { loja = "dog house", procura = { "doghouse", "kennel" } },
	Balanco = { loja = "swing set", procura = { "swing", "swingset" } },
	Varal = { loja = "clothesline", procura = { "clothesline" } },
	CasaVizinha = { loja = "suburban house", procura = {} },
	Cristal = { loja = "crystal", procura = { "crystal" } },
	ArvoreMagica = { loja = "fantasy tree", procura = {} },
	Castelo = { loja = "castle", procura = {} },
}
M.Objetos = OBJETOS

---------------------------------------------------------------------------
-- Peças básicas
---------------------------------------------------------------------------

local function bloco(nome, tamanho, cf, cor, material, pai)
	local p = Instance.new("Part")
	p.Name = nome
	p.Anchored = true
	p.Size = tamanho
	p.CFrame = cf
	p.Color = cor
	p.Material = material or MAT.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = pai
	return p
end

local function semToque(p)
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	return p
end

-- Caixa alinhada aos eixos, dada pelos limites (x0..x1, y0..y1, z0..z1) em volta da origem O.
local function caixa(pai, nome, O, x0, x1, y0, y1, z0, z1, cor, material)
	local tamanho = Vector3.new(math.abs(x1 - x0), math.abs(y1 - y0), math.abs(z1 - z0))
	local centro = O + Vector3.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	return bloco(nome, tamanho, CFrame.new(centro), cor, material, pai)
end

local function pasta(nome, pai)
	local f = Instance.new("Folder")
	f.Name = nome
	f.Parent = pai
	return f
end

-- Vão numa parede: de/ate medidos na coordenada da parede (x ou z), base/topo em altura.
local function vao(inicio, de, ate, faixa)
	return { de - inicio, ate - inicio, faixa[1], faixa[2] }
end

-- Parede reta de p1 até p2 (Vector2: x e z locais), começando na altura y0, com vãos de porta e janela.
-- Cada parede é um Model com o atributo ParedeRemovivel: o diretor de cena some com ela para a câmera entrar.
-- Paredes altas (8 studs ou mais) ganham rodapé, moldura nos vãos e, nas janelas, peitoril, vidro e travessa.
local function parede(pai, nome, O, p1, p2, y0, altura, cor, vaos, material)
	local modelo = Instance.new("Model")
	modelo.Name = nome
	modelo:SetAttribute("ParedeRemovivel", true)
	modelo.Parent = pai

	local a = O + Vector3.new(p1.X, y0, p1.Y)
	local b = O + Vector3.new(p2.X, y0, p2.Y)
	local comprimento = (b - a).Magnitude
	local base = CFrame.lookAt(a, b) -- -Z corre ao longo da parede; X atravessa a espessura
	local detalhe = altura >= 8

	local function pedaco(s0, s1, h0, h1)
		if s1 - s0 < 0.05 or h1 - h0 < 0.05 then
			return
		end
		local cf = base * CFrame.new(0, (h0 + h1) / 2, -(s0 + s1) / 2)
		bloco("Parede", Vector3.new(1, h1 - h0, s1 - s0), cf, cor, material, modelo)
		if detalhe and h0 < 0.05 then
			bloco("Rodape", Vector3.new(1.25, 0.6, s1 - s0), base * CFrame.new(0, 0.3, -(s0 + s1) / 2), COR.rodape, MAT.SmoothPlastic, modelo)
		end
	end

	local function moldura(s0, s1, h0, h1)
		local L, E = 0.35, 1.3 -- largura da moldura e espessura (sai um pouco dos dois lados da parede)
		local meio = (s0 + s1) / 2
		bloco("Moldura", Vector3.new(E, L, s1 - s0 + 2 * L), base * CFrame.new(0, h1 + L / 2, -meio), COR.moldura, MAT.SmoothPlastic, modelo)
		for _, s in ipairs({ s0 - L / 2, s1 + L / 2 }) do
			bloco("Moldura", Vector3.new(E, h1 - h0, L), base * CFrame.new(0, (h0 + h1) / 2, -s), COR.moldura, MAT.SmoothPlastic, modelo)
		end
		if h0 > 0.05 then -- janela
			bloco("Peitoril", Vector3.new(E + 0.8, 0.35, s1 - s0 + 2 * L + 0.4), base * CFrame.new(0, h0 - 0.175, -meio), COR.moldura, MAT.SmoothPlastic, modelo)
			local vidro = bloco("Vidro", Vector3.new(0.15, h1 - h0, s1 - s0), base * CFrame.new(0, (h0 + h1) / 2, -meio), COR.vidro, MAT.Glass, modelo)
			vidro.Transparency = 0.65
			vidro.CastShadow = false
			bloco("Travessa", Vector3.new(0.3, h1 - h0, 0.25), base * CFrame.new(0, (h0 + h1) / 2, -meio), COR.moldura, MAT.SmoothPlastic, modelo)
		end
	end

	local s = 0
	for _, v in ipairs(vaos or {}) do
		pedaco(s, v[1], 0, altura)
		pedaco(v[1], v[2], 0, v[3])
		pedaco(v[1], v[2], v[4], altura)
		if detalhe then
			moldura(v[1], v[2], v[3], math.min(v[4], altura))
		end
		s = v[2]
	end
	pedaco(s, comprimento, 0, altura)
	return modelo
end

-- Cilindro em pé (o cilindro do Roblox deita no eixo X; gira para ficar em pé).
local function cilindro(pai, nome, O, centro, altura, diametro, cor, material)
	local cf = CFrame.new(O + centro) * CFrame.Angles(0, 0, math.rad(90))
	local p = bloco(nome, Vector3.new(altura, diametro, diametro), cf, cor, material, pai)
	p.Shape = Enum.PartType.Cylinder
	return p
end

-- Ponto de luz invisível. "grupo" (Casa, Rua, Tocha, Estudio) diz como o clima acende e apaga (CLIMAS.luzes).
local function lampada(pai, nome, O, pos, cor, brilho, alcance, grupo)
	local p = semToque(bloco(nome, Vector3.new(0.4, 0.4, 0.4), CFrame.new(O + pos), cor, MAT.SmoothPlastic, pai))
	p.Transparency = 1
	local l = Instance.new("PointLight")
	l.Color = cor
	l.Brightness = brilho
	l.Range = alcance
	l.Shadows = true
	l.Parent = p
	p:SetAttribute("Grupo", grupo)
	p:SetAttribute("Brilho", brilho)
	return p
end

-- Luz de teto de um cômodo: luminária redonda e a luz quente logo abaixo.
local function luz(pai, nome, O, pos, cor, brilho, alcance)
	local disco = cilindro(pai, nome .. "_Luminaria", O, pos + Vector3.new(0, 0.15, 0), 0.3, 2.2, rgb(250, 248, 242), MAT.SmoothPlastic)
	semToque(disco)
	return lampada(pai, nome, O, pos - Vector3.new(0, 0.6, 0), cor or rgb(255, 226, 190), brilho or 1.2, alcance or 22, "Casa")
end

-- Marca de câmera: olha de "pos" para "alvo". O atributo FOV é o campo de visão sugerido (docs/05, seção 4).
local function camera(pai, nome, O, pos, alvo, fov)
	local p = semToque(bloco("Camera_" .. nome, Vector3.new(1, 1, 1), CFrame.lookAt(O + pos, O + alvo), rgb(255, 80, 80), MAT.SmoothPlastic, pai))
	p.Transparency = 1
	p:SetAttribute("FOV", fov or 55)
	return p
end

-- Marca de ator: onde o personagem fica, virado para "olhar".
local function ator(pai, nome, O, pos, olhar)
	local p = semToque(bloco("Ator_" .. nome, Vector3.new(2, 0.2, 2), CFrame.lookAt(O + pos, O + olhar), rgb(80, 255, 120), MAT.SmoothPlastic, pai))
	p.Transparency = 1
	return p
end

-- Lugar de um objeto: caixa azul do tamanho que o objeto vai ocupar, apoiada no chão (o centro fica metade da altura
-- acima do piso). A frente do objeto olha para o -Z da caixa; "giro" em graus vira a caixa.
local function lugar(pai, nome, O, centro, tamanho, tipo, giro)
	local def = OBJETOS[tipo]
	assert(def, "Tipo de objeto desconhecido: " .. tostring(tipo))
	local cf = CFrame.new(O + centro) * CFrame.Angles(0, math.rad(giro or 0), 0)
	local p = semToque(bloco("Lugar_" .. nome, tamanho, cf, COR.lugar, MAT.SmoothPlastic, pai))
	p.Transparency = 0.7
	p:SetAttribute("Tipo", tipo)
	p:SetAttribute("Loja", def.loja)
	return p
end

---------------------------------------------------------------------------
-- Bairro: casa dos Tuti, quintal e rua
---------------------------------------------------------------------------

local function construirCasa(pai, O, marcas, lugares)
	local casa = pasta("Casa", pai)
	local W, D = 22, 16 -- metade da largura (x) e da profundidade (z)
	local A2 = ANDAR -- piso do 2º andar
	local TOPO = A2 + 11 -- teto do 2º andar

	-- Pisos do térreo, um por cômodo (cada um com seu material).
	caixa(casa, "Piso_Sala", O, -W, 2, -1, 0, -D, D, COR.piso_madeira, MAT.WoodPlanks)
	caixa(casa, "Piso_Cozinha", O, 2, W, -1, 0, -D, 0, COR.piso_cozinha, MAT.Marble)
	caixa(casa, "Piso_Hall", O, 2, W, -1, 0, 0, D, COR.piso_madeira, MAT.WoodPlanks)

	-- Laje entre os andares, com o buraco da escada (x 4..20, z 10..16).
	local laje = pasta("Laje", casa)
	caixa(laje, "Laje", O, -W, W, A2 - 1, A2, -D, 10, COR.laje, MAT.SmoothPlastic)
	caixa(laje, "Laje", O, -W, 4, A2 - 1, A2, 10, D, COR.laje, MAT.SmoothPlastic)
	caixa(laje, "Laje", O, 20, W, A2 - 1, A2, 10, D, COR.laje, MAT.SmoothPlastic)
	-- Pisos do 2º andar por cima da laje.
	caixa(casa, "Piso_QuartoPipoZuzu", O, -W, 2, A2, A2 + 0.2, -D, D, COR.carpete, MAT.Fabric)
	caixa(casa, "Piso_QuartoKika", O, 2, W, A2, A2 + 0.2, -D, 0, COR.piso_madeira, MAT.WoodPlanks)
	caixa(casa, "Piso_HallCima", O, 2, W, A2, A2 + 0.2, 0, 10, COR.piso_madeira, MAT.WoodPlanks)

	-- Escada: 16 degraus de 0,75 de altura, subindo no sentido +x.
	local escada = pasta("Escada", casa)
	for i = 0, 15 do
		caixa(escada, "Degrau", O, 4 + i, 5 + i, 0, 0.75 * (i + 1), 10.5, 15.5, COR.piso_madeira, MAT.WoodPlanks)
	end
	parede(escada, "Guarda_Corpo", O, Vector2.new(4, 10), Vector2.new(20, 10), A2, 3, COR.hall)

	-- Forro do 2º andar e telhado de duas águas (cumeeira no sentido x). Os dois são removíveis: a câmera filma de cima.
	local forro = caixa(casa, "Forro", O, -W - 0.5, W + 0.5, TOPO, TOPO + 1, -D - 0.5, D + 0.5, COR.teto, MAT.SmoothPlastic)
	forro:SetAttribute("ParedeRemovivel", true)
	local telhado = Instance.new("Model")
	telhado.Name = "Telhado"
	telhado:SetAttribute("ParedeRemovivel", true)
	telhado.Parent = casa
	local H, BEIRAL, Y = 7, 1.5, TOPO + 1
	-- A rampa da WedgePart fica na frente (-Z) e a face alta atrás (+Z). A água da frente gira 180° para descer
	-- para a rua (+z); a do fundo desce para -z. As duas têm a face alta no meio (z = 0), formando a cumeeira.
	for _, lado in ipairs({ 1, -1 }) do
		local giro = CFrame.Angles(0, lado == 1 and math.pi or 0, 0)
		local agua = Instance.new("WedgePart")
		agua.Name = "Agua"
		agua.Anchored = true
		agua.Size = Vector3.new(2 * W + 2 * BEIRAL, H, D + BEIRAL)
		agua.CFrame = CFrame.new(O + Vector3.new(0, Y + H / 2, lado * (D + BEIRAL) / 2)) * giro
		agua.Color = COR.telha
		agua.Material = MAT.Slate
		agua.Parent = telhado
		-- Oitões: os triângulos de parede nas pontas do telhado.
		for _, x in ipairs({ -W, W }) do
			local oitao = Instance.new("WedgePart")
			oitao.Name = "Oitao"
			oitao.Anchored = true
			oitao.Size = Vector3.new(1, H - 0.4, D)
			oitao.CFrame = CFrame.new(O + Vector3.new(x, Y + (H - 0.4) / 2, lado * D / 2)) * giro
			oitao.Color = COR.fachada
			oitao.Material = MAT.SmoothPlastic
			oitao.Parent = telhado
		end
	end
	bloco("Cumeeira", Vector3.new(2 * W + 2 * BEIRAL + 0.4, 0.6, 1.2), CFrame.new(O + Vector3.new(0, Y + H, 0)), COR.cumeeira, MAT.Slate, telhado)

	-- Paredes externas, térreo e 2º andar. A frente da casa olha para +z (a rua).
	local paredes = pasta("Paredes", casa)
	for andar = 0, 1 do
		local y0 = andar * A2
		local h = andar == 0 and A2 or (TOPO - A2)
		local sufixo = andar == 0 and "_Terreo" or "_Cima"
		local frente = andar == 0
				and { vao(-W - 0.5, -20, -16, JANELA), vao(-W - 0.5, -14, -10, PORTA), vao(-W - 0.5, -6, -2, JANELA), vao(-W - 0.5, 8, 12, JANELA) }
			or { vao(-W - 0.5, -18, -12, JANELA), vao(-W - 0.5, -6, -2, JANELA), vao(-W - 0.5, 8, 14, JANELA) }
		local fundo = andar == 0
				and { vao(-W - 0.5, -18, -12, JANELA), vao(-W - 0.5, 6, 10, JANELA), vao(-W - 0.5, 14, 18, PORTA) }
			or { vao(-W - 0.5, -16, -10, JANELA), vao(-W - 0.5, 10, 16, JANELA) }
		parede(paredes, "Frente" .. sufixo, O, Vector2.new(-W - 0.5, D), Vector2.new(W + 0.5, D), y0, h, COR.fachada, frente)
		parede(paredes, "Fundo" .. sufixo, O, Vector2.new(-W - 0.5, -D), Vector2.new(W + 0.5, -D), y0, h, COR.fachada, fundo)
		parede(paredes, "Esquerda" .. sufixo, O, Vector2.new(-W, -D), Vector2.new(-W, D), y0, h, COR.fachada, { vao(-D, -4, 4, JANELA) })
		parede(paredes, "Direita" .. sufixo, O, Vector2.new(W, -D), Vector2.new(W, D), y0, h, COR.fachada, { vao(-D, -10, -6, JANELA) })
	end

	-- Paredes de dentro.
	-- Térreo: sala | cozinha (porta) e sala | hall (vão largo); cozinha | hall (porta).
	parede(paredes, "Sala_Cozinha", O, Vector2.new(2, -D), Vector2.new(2, 0), 0, A2, COR.sala, { vao(-D, -10, -6, PORTA) })
	parede(paredes, "Sala_Hall", O, Vector2.new(2, 0), Vector2.new(2, D), 0, A2, COR.sala, { vao(0, 2, 8, { 0, 9 }) })
	parede(paredes, "Cozinha_Hall", O, Vector2.new(2, 0), Vector2.new(W, 0), 0, A2, COR.cozinha, { vao(2, 8, 12, PORTA) })
	-- 2º andar: quarto do Pipo e da Zuzu | hall (porta); quarto da Kika | hall (porta).
	parede(paredes, "QuartoPipo_Hall", O, Vector2.new(2, -D), Vector2.new(2, D), A2, TOPO - A2, COR.quartoPipo, { vao(-D, 4, 8, PORTA) })
	parede(paredes, "QuartoKika_Hall", O, Vector2.new(2, 0), Vector2.new(W, 0), A2, TOPO - A2, COR.quartoKika, { vao(2, 14, 18, PORTA) })

	-- Entrada: degrau, marquise sobre a porta e arandela (acende à noite com os postes).
	caixa(casa, "Degrau_Entrada", O, -15, -9, -1, 0.4, D + 0.5, D + 3, COR.calcada, MAT.Concrete)
	caixa(casa, "Marquise", O, -16, -8, 9.4, 9.8, D + 0.5, D + 4, COR.moldura, MAT.SmoothPlastic)
	lampada(casa, "Arandela_Entrada", O, Vector3.new(-12, 8.9, D + 1.2), rgb(255, 214, 160), 1, 14, "Rua")

	-- Luzes (uma por cômodo), quentes e contidas.
	local luzes = pasta("Luzes", casa)
	luz(luzes, "Luz_Sala", O, Vector3.new(-10, A2 - 1.2, 0))
	luz(luzes, "Luz_Cozinha", O, Vector3.new(12, A2 - 1.2, -8), rgb(255, 240, 220))
	luz(luzes, "Luz_Hall", O, Vector3.new(12, A2 - 1.2, 6))
	luz(luzes, "Luz_QuartoPipoZuzu", O, Vector3.new(-10, TOPO - 0.4, 0))
	luz(luzes, "Luz_QuartoKika", O, Vector3.new(12, TOPO - 0.4, -8))
	luz(luzes, "Luz_HallCima", O, Vector3.new(12, TOPO - 0.4, 4))

	-- Objetos de dentro (a maioria sem modelo da conta Roblox: ficam como lugar até você escolher na Toolbox).
	-- Caixas no tamanho de um R6 (5 studs de altura): sofá fundo o bastante, cama que cabe o corpo, mesa com cadeiras.
	lugar(lugares, "Sofa", O, Vector3.new(-10, 1.8, 10), Vector3.new(10, 3.6, 5.2), "Sofa", 180)
	lugar(lugares, "TV", O, Vector3.new(-10, 3, -14.5), Vector3.new(8, 6, 1.5), "TV")
	lugar(lugares, "Tapete", O, Vector3.new(-10, 0.1, 0), Vector3.new(12, 0.2, 8), "Tapete")
	lugar(lugares, "Roteador", O, Vector3.new(-20.5, 3.5, -10), Vector3.new(1, 1, 1.5), "Roteador")
	lugar(lugares, "Vaso_Sala", O, Vector3.new(-19.5, 2.3, 13.5), Vector3.new(2.4, 4.6, 2.2), "Vaso")
	lugar(lugares, "Geladeira", O, Vector3.new(20, 4.5, -14), Vector3.new(4, 9, 3.5), "Geladeira")
	lugar(lugares, "Fogao", O, Vector3.new(14, 2, -14.5), Vector3.new(4, 4, 3), "Fogao")
	lugar(lugares, "Mesa_Cozinha", O, Vector3.new(11, 2.5, -6), Vector3.new(8, 5, 8), "MesaJantar")
	lugar(lugares, "Vaso_Hall", O, Vector3.new(20, 1.4, 2), Vector3.new(2, 2.8, 2), "Arbusto")
	lugar(lugares, "Cama_Pipo", O, Vector3.new(-18, A2 + 1.75, -10), Vector3.new(5, 3.5, 8), "Cama")
	lugar(lugares, "Cama_Zuzu", O, Vector3.new(-18, A2 + 1.75, 8), Vector3.new(5, 3.5, 8), "Cama")
	lugar(lugares, "Escrivaninha_Pipo", O, Vector3.new(-4, A2 + 2, -14.5), Vector3.new(6, 4, 3), "Escrivaninha")
	lugar(lugares, "Cama_Kika", O, Vector3.new(18, A2 + 1.75, -10), Vector3.new(5, 3.5, 8), "Cama")
	lugar(lugares, "Caixa_Hall_1", O, Vector3.new(17, A2 + 1.3, 6), Vector3.new(2.2, 2.2, 2.2), "CaixaPapelao", 15)
	lugar(lugares, "Caixa_Hall_2", O, Vector3.new(19.5, A2 + 1, 7.5), Vector3.new(1.6, 1.6, 1.6), "CaixaPapelao", -20)

	-- Marcas de ator.
	ator(marcas, "Sala_Sofa", O, Vector3.new(-10, 0.1, 9), Vector3.new(-10, 0.1, -14))
	ator(marcas, "Sala_TV", O, Vector3.new(-10, 0.1, -10), Vector3.new(-10, 0.1, 10))
	ator(marcas, "Cozinha_Geladeira", O, Vector3.new(18, 0.1, -10), Vector3.new(18, 0.1, -16))
	ator(marcas, "Cozinha_Mesa", O, Vector3.new(11, 0.1, -2.5), Vector3.new(11, 0.1, -6))
	ator(marcas, "Hall_PeDaEscada", O, Vector3.new(4, 0.1, 13), Vector3.new(20, 0.1, 13))
	ator(marcas, "Porta_Frente", O, Vector3.new(-12, 0.5, 18), Vector3.new(-12, 0.5, 10))
	ator(marcas, "Quarto_Pipo", O, Vector3.new(-12, A2 + 0.3, -6), Vector3.new(-4, A2 + 0.3, -14))
	ator(marcas, "Quarto_Kika", O, Vector3.new(14, A2 + 0.3, -6), Vector3.new(18, A2 + 0.3, -10))

	-- Marcas de câmera (enquadramento em pé; FOV conforme o plano).
	camera(marcas, "Casa_Fachada", O, Vector3.new(-6, 7, 70), Vector3.new(-6, 10, 0), 60)
	camera(marcas, "Sala_Aberto", O, Vector3.new(0, 9, 14), Vector3.new(-14, 3, -6), 70)
	camera(marcas, "Sala_Sofa_Close", O, Vector3.new(-10, 5, 2), Vector3.new(-10, 4.5, 9), 50)
	camera(marcas, "Cozinha_Aberto", O, Vector3.new(4, 9, -1.5), Vector3.new(18, 3, -12), 70)
	camera(marcas, "Escada_DeBaixo", O, Vector3.new(4, 2, 13), Vector3.new(20, 12, 13), 60)
	camera(marcas, "Quarto_Pipo_Aberto", O, Vector3.new(0, A2 + 9, 14), Vector3.new(-16, A2 + 2, -8), 70)
	return casa
end

local function construirQuintalERua(pai, O, marcas, lugares)
	local externo = pasta("Externo", pai)
	local D = 16

	-- Chão de grama de todo o bairro (fica 0,1 abaixo dos pisos para não piscar) e chão ao longe, além da rua.
	caixa(externo, "Grama", O, -160, 160, -2, -0.1, -160, 30, COR.grama, MAT.Grass)
	caixa(externo, "Grama_Longe", O, -160, 160, -2, -0.1, 58, 220, COR.grama, MAT.Grass)

	-- Frente: canteiros de terra junto da casa e entrada da garagem.
	caixa(externo, "Canteiro_Frente_1", O, -21, -15.5, -0.1, 0.3, D + 0.5, D + 2.5, COR.terra, MAT.Ground)
	caixa(externo, "Canteiro_Frente_2", O, -8.5, 8, -0.1, 0.3, D + 0.5, D + 2.5, COR.terra, MAT.Ground)
	caixa(externo, "Caminho_Porta", O, -14, -10, -1, 0.15, D + 3, 30, COR.calcada, MAT.Concrete)
	caixa(externo, "Entrada_Garagem", O, 10, 18, -1, 0.15, D + 0.5, 30, COR.calcada, MAT.Concrete)

	-- Quintal: cerca baixa de madeira em volta (atrás da casa) e canteiro.
	local cerca = pasta("Cerca", externo)
	parede(cerca, "Cerca_Fundo", O, Vector2.new(-40, -60), Vector2.new(40, -60), 0, 4, COR.cerca, nil, MAT.WoodPlanks)
	parede(cerca, "Cerca_Esquerda", O, Vector2.new(-40, -60), Vector2.new(-40, -16), 0, 4, COR.cerca, nil, MAT.WoodPlanks)
	parede(cerca, "Cerca_Direita", O, Vector2.new(40, -60), Vector2.new(40, -16), 0, 4, COR.cerca, { vao(-60, -40, -34, { 0, 4 }) }, MAT.WoodPlanks)
	caixa(externo, "Canteiro", O, -36, -24, -0.1, 0.3, -56, -48, COR.terra, MAT.Ground)
	caixa(externo, "Piso_Varanda", O, -20, -4, -1, 0.15, -30, -18, COR.calcada, MAT.Slate)

	-- Rua: calçada com guia, asfalto com faixa tracejada e faixa de pedestres, calçada do outro lado.
	caixa(externo, "Calcada", O, -160, 160, -1, CALCADA, 30, 35.6, COR.calcada, MAT.Concrete)
	caixa(externo, "Guia", O, -160, 160, -1, CALCADA + 0.05, 35.6, 36, COR.guia, MAT.Concrete)
	caixa(externo, "Asfalto", O, -160, 160, -1, 0, 36, 52, COR.asfalto, MAT.Asphalt)
	caixa(externo, "Guia_Oposta", O, -160, 160, -1, CALCADA + 0.05, 52, 52.4, COR.guia, MAT.Concrete)
	caixa(externo, "Calcada_Oposta", O, -160, 160, -1, CALCADA, 52.4, 58, COR.calcada, MAT.Concrete)
	local faixas = pasta("Faixas", externo)
	for x = -156, 152, 8 do
		caixa(faixas, "Tracejado", O, x, x + 4, 0, 0.05, 43.8, 44.2, COR.faixa, MAT.SmoothPlastic)
	end
	for z = 37, 50, 2 do
		caixa(faixas, "Faixa_Pedestre", O, 26, 34, 0, 0.06, z, z + 1, COR.faixa, MAT.SmoothPlastic)
	end

	-- Frente da casa.
	lugar(lugares, "Vaso_Porta_1", O, Vector3.new(-16.5, 0.3 + 2.3, D + 1.5), Vector3.new(2.4, 4.6, 2.2), "Vaso")
	lugar(lugares, "Vaso_Porta_2", O, Vector3.new(-7.5, 0.3 + 2.3, D + 1.5), Vector3.new(2.4, 4.6, 2.2), "Vaso")
	for i, x in ipairs({ -19, -3, 2, 6 }) do
		lugar(lugares, "Arbusto_Frente_" .. i, O, Vector3.new(x, 0.3 + 1.4, D + 1.5), Vector3.new(2, 2.8, 2), "Arbusto")
	end
	lugar(lugares, "Floreira_Janela_1", O, Vector3.new(-18, 2.7, D + 1.1), Vector3.new(3.6, 1.8, 1.3), "FloreiraJanela", 180)
	lugar(lugares, "Floreira_Janela_2", O, Vector3.new(-4, 2.7, D + 1.1), Vector3.new(3.6, 1.8, 1.3), "FloreiraJanela", 180)
	lugar(lugares, "Floreira_Janela_3", O, Vector3.new(10, 2.7, D + 1.1), Vector3.new(3.6, 1.8, 1.3), "FloreiraJanela", 180)
	lugar(lugares, "Floreira_Janela_4", O, Vector3.new(-15, ANDAR + 2.9, D + 1.1), Vector3.new(5, 1.8, 1.3), "FloreiraJanela", 180)
	lugar(lugares, "Caixa_Correio", O, Vector3.new(-7.5, CALCADA + 2.1, 31.5), Vector3.new(2.4, 4.2, 2.2), "CaixaCorreio", 180)
	lugar(lugares, "Carro_Garagem", O, Vector3.new(14, 0.15 + 3.5, 24), Vector3.new(8, 7, 14), "Carro")

	-- Quintal.
	lugar(lugares, "Arvore_Quintal_1", O, Vector3.new(-28, 10, -40), Vector3.new(10, 20, 10), "Arvore")
	lugar(lugares, "Arvore_Quintal_2", O, Vector3.new(30, 10, -50), Vector3.new(10, 20, 10), "Arvore")
	lugar(lugares, "GuardaSol_Varanda", O, Vector3.new(-12, 0.15 + 4.1, -24), Vector3.new(10, 8.2, 10), "GuardaSol")
	lugar(lugares, "Mesa_Varanda", O, Vector3.new(-12, 0.15 + 1.45, -24), Vector3.new(3.5, 2.9, 3.5), "MesaCafe")
	lugar(lugares, "Cadeira_Varanda_1", O, Vector3.new(-14.8, 0.15 + 1.55, -24), Vector3.new(1.6, 3.1, 1.9), "CadeiraCafe", -90)
	lugar(lugares, "Cadeira_Varanda_2", O, Vector3.new(-9.2, 0.15 + 1.55, -24), Vector3.new(1.6, 3.1, 1.9), "CadeiraCafe", 90)
	lugar(lugares, "Floreira_Quintal", O, Vector3.new(-30, 0.3 + 1.4, -52), Vector3.new(5, 2.7, 1.6), "Floreira")
	lugar(lugares, "Casinha_Pudim", O, Vector3.new(26, 2.5, -24), Vector3.new(5, 5, 5), "CasinhaCachorro")
	lugar(lugares, "Balanco", O, Vector3.new(-6, 5, -46), Vector3.new(8, 10, 4), "Balanco")
	lugar(lugares, "Varal", O, Vector3.new(8, 3, -54), Vector3.new(14, 6, 1), "Varal")

	-- Rua: postes dos dois lados, árvores, banco, lixeira, hidrante, carros e as casas vizinhas.
	for i, p in ipairs({ { -50, 34.6 }, { 20, 34.6 }, { -30, 53.6 }, { 40, 53.6 } }) do
		lugar(lugares, "Poste_" .. i, O, Vector3.new(p[1], CALCADA + 7.5, p[2]), Vector3.new(4.5, 15, 2), "Poste")
		lampada(externo, "Luz_Poste_" .. i, O, Vector3.new(p[1], CALCADA + 14, p[2]), rgb(255, 206, 150), 1.6, 30, "Rua")
	end
	for i, x in ipairs({ -60, 0, 60 }) do
		lugar(lugares, "Arvore_Rua_" .. i, O, Vector3.new(x, CALCADA + 10, 55.5), Vector3.new(10, 20, 10), "Arvore")
	end
	lugar(lugares, "Banco_Rua", O, Vector3.new(-14, CALCADA + 1.8, 56), Vector3.new(7, 3.6, 2.2), "Banco")
	lugar(lugares, "Lixeira_Rua", O, Vector3.new(-8.5, CALCADA + 1.7, 56.5), Vector3.new(2, 3.4, 2), "Lixeira")
	lugar(lugares, "SacoLixo_Rua", O, Vector3.new(-6.6, CALCADA + 0.9, 56.8), Vector3.new(1.9, 1.8, 2.5), "SacoLixo", 30)
	lugar(lugares, "Hidrante", O, Vector3.new(24, CALCADA + 1.5, 34.2), Vector3.new(1.7, 3, 1.6), "Hidrante")
	lugar(lugares, "Carro_Rua", O, Vector3.new(-40, 3.5, 40), Vector3.new(16, 7, 8), "Carro")
	lugar(lugares, "Van_Rua", O, Vector3.new(64, 3.5, 48.5), Vector3.new(16, 7.5, 8.5), "Van")
	lugar(lugares, "Casa_Vizinha_1", O, Vector3.new(-70, 12, 0), Vector3.new(30, 24, 30), "CasaVizinha")
	lugar(lugares, "Casa_Vizinha_2", O, Vector3.new(70, 12, 0), Vector3.new(30, 24, 30), "CasaVizinha")

	-- Prédios ao longe, atrás da rua: dão profundidade aos planos abertos (a névoa da atmosfera clareia um pouco).
	for i, p in ipairs({ { -130, 140 }, { -70, 165 }, { -10, 135 }, { 50, 160 }, { 110, 140 } }) do
		lugar(lugares, "Predio_" .. i, O, Vector3.new(p[1], 50, p[2]), Vector3.new(42, 100, 42), "Predio")
	end

	ator(marcas, "Quintal_Centro", O, Vector3.new(0, 0, -36), Vector3.new(0, 0, -16))
	ator(marcas, "Calcada_Frente", O, Vector3.new(-12, CALCADA + 0.1, 33), Vector3.new(-12, CALCADA + 0.1, 16))
	ator(marcas, "Rua_Faixa", O, Vector3.new(30, 0.1, 44), Vector3.new(30, 0.1, 58))

	camera(marcas, "Quintal_Aberto", O, Vector3.new(0, 12, -70), Vector3.new(0, 4, -30), 65)
	camera(marcas, "Rua_Aberto", O, Vector3.new(60, 10, 46), Vector3.new(-20, 4, 36), 60)
	camera(marcas, "Calcada_DeBaixo", O, Vector3.new(-12, 1.5, 38), Vector3.new(-12, 6, 30), 60)
	return externo
end

---------------------------------------------------------------------------
-- Escola: sala de aula, corredor, refeitório e pátio
---------------------------------------------------------------------------

local function construirEscola(pai, O, marcas, lugares)
	local escola = pasta("Escola", pai)
	local W = 30

	caixa(escola, "Chao", O, -50, 50, -2, -0.1, -40, 60, COR.grama, MAT.Grass)
	caixa(escola, "Piso_Sala", O, -W, 2, -1, 0, -20, 4, COR.piso_madeira, MAT.WoodPlanks)
	caixa(escola, "Piso_Refeitorio", O, 2, W, -1, 0, -20, 4, COR.piso_cozinha, MAT.Marble)
	caixa(escola, "Piso_Corredor", O, -W, W, -1, 0, 4, 12, COR.piso_cozinha, MAT.Marble)
	caixa(escola, "Faixa_Corredor", O, -W, W, 0, 0.03, 7.6, 8.4, COR.quadra, MAT.SmoothPlastic)
	caixa(escola, "Patio", O, -W, W, -1, 0.1, 12, 44, COR.patio, MAT.Concrete)
	caixa(escola, "Quadra", O, -12, 12, 0.1, 0.14, 26, 44, COR.quadra, MAT.SmoothPlastic)
	caixa(escola, "Quadra_Linha", O, -12, 12, 0.14, 0.17, 34.8, 35.2, COR.faixa, MAT.SmoothPlastic)
	local teto = caixa(escola, "Teto", O, -W - 0.5, W + 0.5, ANDAR, ANDAR + 1, -20.5, 12.5, COR.teto, MAT.SmoothPlastic)
	teto:SetAttribute("ParedeRemovivel", true)
	local beiral = caixa(escola, "Beiral", O, -W - 1.5, W + 1.5, ANDAR + 1, ANDAR + 1.6, -21.5, 13.5, COR.moldura, MAT.SmoothPlastic)
	beiral:SetAttribute("ParedeRemovivel", true)

	local paredes = pasta("Paredes", escola)
	parede(paredes, "Fundo", O, Vector2.new(-W - 0.5, -20), Vector2.new(W + 0.5, -20), 0, ANDAR, COR.escola, {
		vao(-W - 0.5, -24, -16, JANELA),
		vao(-W - 0.5, -10, -2, JANELA),
		vao(-W - 0.5, 8, 16, JANELA),
		vao(-W - 0.5, 20, 26, JANELA),
	})
	parede(paredes, "Frente", O, Vector2.new(-W - 0.5, 12), Vector2.new(W + 0.5, 12), 0, ANDAR, COR.escola, {
		vao(-W - 0.5, -20, -12, JANELA),
		vao(-W - 0.5, -3, 3, PORTA),
		vao(-W - 0.5, 12, 20, JANELA),
	})
	parede(paredes, "Esquerda", O, Vector2.new(-W, -20), Vector2.new(-W, 12), 0, ANDAR, COR.escola)
	parede(paredes, "Direita", O, Vector2.new(W, -20), Vector2.new(W, 12), 0, ANDAR, COR.escola, { vao(-20, -14, -6, JANELA) })
	parede(paredes, "Sala_Corredor", O, Vector2.new(-W, 4), Vector2.new(W, 4), 0, ANDAR, COR.escola_dentro, {
		vao(-W, -8, -4, PORTA),
		vao(-W, 14, 20, PORTA),
	})
	parede(paredes, "Sala_Refeitorio", O, Vector2.new(2, -20), Vector2.new(2, 4), 0, ANDAR, COR.escola_dentro)

	-- Lousa na parede da esquerda da sala (a frente da turma olha para -x).
	caixa(escola, "Lousa", O, -W + 0.5, -W + 0.8, 3.5, 9, -16, 0, COR.lousa, MAT.SmoothPlastic)
	caixa(escola, "Moldura_Lousa", O, -W + 0.5, -W + 0.9, 3.2, 3.5, -16.3, 0.3, rgb(150, 110, 80), MAT.Wood)
	-- Marquise da entrada.
	caixa(escola, "Marquise", O, -5, 5, 9.4, 9.8, 12.5, 17, COR.moldura, MAT.SmoothPlastic)

	local luzes = pasta("Luzes", escola)
	for _, z in ipairs({ -14, -4 }) do
		luz(luzes, "Luz_Sala", O, Vector3.new(-14, ANDAR - 0.4, z), rgb(245, 248, 255), 1.1, 20)
		luz(luzes, "Luz_Refeitorio", O, Vector3.new(16, ANDAR - 0.4, z), rgb(245, 248, 255), 1.1, 20)
	end
	luz(luzes, "Luz_Corredor", O, Vector3.new(0, ANDAR - 0.4, 8), rgb(245, 248, 255), 1, 24)

	-- Sala: mesa do professor e carteiras em 3 colunas e 3 fileiras, viradas para a lousa.
	lugar(lugares, "Mesa_Professor", O, Vector3.new(-24, 1.75, -12), Vector3.new(4, 3.5, 7), "MesaProfessor")
	for fila = 0, 2 do
		for coluna = 0, 2 do
			local x = -18 + fila * 6
			local z = -16 + coluna * 6
			lugar(lugares, ("Carteira_%d_%d"):format(fila + 1, coluna + 1), O, Vector3.new(x, 1.5, z), Vector3.new(3, 3, 3), "Carteira", 90)
		end
	end
	lugar(lugares, "Vaso_Sala", O, Vector3.new(-1.5, 2.3, -18.2), Vector3.new(2.4, 4.6, 2.2), "Vaso")
	-- Refeitório: 4 mesas redondas com 2 cadeiras cada.
	for i, p in ipairs({ { 10, -14 }, { 21, -14 }, { 10, -5 }, { 21, -5 } }) do
		lugar(lugares, "Mesa_Refeitorio_" .. i, O, Vector3.new(p[1], 1.45, p[2]), Vector3.new(3.5, 2.9, 3.5), "MesaCafe")
		lugar(lugares, ("Cadeira_Refeitorio_%d_1"):format(i), O, Vector3.new(p[1] - 2.8, 1.55, p[2]), Vector3.new(1.6, 3.1, 1.9), "CadeiraCafe", -90)
		lugar(lugares, ("Cadeira_Refeitorio_%d_2"):format(i), O, Vector3.new(p[1] + 2.8, 1.55, p[2]), Vector3.new(1.6, 3.1, 1.9), "CadeiraCafe", 90)
	end
	lugar(lugares, "Lixeira_Refeitorio", O, Vector3.new(28, 1.7, 2), Vector3.new(2, 3.4, 2), "Lixeira")
	-- Corredor e pátio.
	lugar(lugares, "Armarios_Corredor", O, Vector3.new(-14, 4, 11), Vector3.new(16, 8, 1.5), "Armarios")
	lugar(lugares, "Vaso_Corredor_1", O, Vector3.new(-28, 2.3, 8), Vector3.new(2.4, 4.6, 2.2), "Vaso")
	lugar(lugares, "Vaso_Corredor_2", O, Vector3.new(28, 2.3, 8), Vector3.new(2.4, 4.6, 2.2), "Vaso")
	lugar(lugares, "Cesta_Basquete", O, Vector3.new(0, 7, 42), Vector3.new(6, 14, 2), "CestaBasquete")
	lugar(lugares, "Arvore_Patio_1", O, Vector3.new(-22, 10, 34), Vector3.new(10, 20, 10), "Arvore")
	lugar(lugares, "Arvore_Patio_2", O, Vector3.new(22, 10, 38), Vector3.new(10, 20, 10), "Arvore")
	lugar(lugares, "Banco_Patio_1", O, Vector3.new(-22, 0.1 + 1.8, 24), Vector3.new(7, 3.6, 2.2), "Banco", -90)
	lugar(lugares, "Banco_Patio_2", O, Vector3.new(22, 0.1 + 1.8, 26), Vector3.new(7, 3.6, 2.2), "Banco", 90)
	lugar(lugares, "Lixeira_Patio", O, Vector3.new(-22, 0.1 + 1.7, 19), Vector3.new(2, 3.4, 2), "Lixeira")
	lugar(lugares, "Floreira_Entrada_1", O, Vector3.new(-8, 0.1 + 1.4, 14), Vector3.new(5, 2.7, 1.6), "Floreira")
	lugar(lugares, "Floreira_Entrada_2", O, Vector3.new(8, 0.1 + 1.4, 14), Vector3.new(5, 2.7, 1.6), "Floreira")

	ator(marcas, "Professor_Lousa", O, Vector3.new(-26, 0.1, -8), Vector3.new(-10, 0.1, -8))
	ator(marcas, "Carteira_Pipo", O, Vector3.new(-12, 0.1, -10), Vector3.new(-30, 0.1, -10))
	ator(marcas, "Corredor", O, Vector3.new(0, 0.1, 8), Vector3.new(-20, 0.1, 8))
	ator(marcas, "Patio_Centro", O, Vector3.new(0, 0.2, 28), Vector3.new(0, 0.2, 12))

	camera(marcas, "Sala_DaLousa", O, Vector3.new(-28, 8, -8), Vector3.new(-8, 3, -8), 70)
	camera(marcas, "Sala_DoFundo", O, Vector3.new(0, 9, -8), Vector3.new(-28, 5, -8), 65)
	camera(marcas, "Corredor_Longo", O, Vector3.new(28, 6, 8), Vector3.new(-28, 4, 8), 55)
	camera(marcas, "Escola_Fachada", O, Vector3.new(0, 6, 60), Vector3.new(0, 7, 12), 60)
	return escola
end

---------------------------------------------------------------------------
-- Mundo da imaginação: ilha flutuante
---------------------------------------------------------------------------

local function construirImaginacao(pai, O, marcas, lugares)
	local mundo = pasta("Imaginacao", pai)
	-- Ilha principal: tampo de grama e camadas de pedra que afinam para baixo.
	cilindro(mundo, "Ilha_Grama", O, Vector3.new(0, -1, 0), 2, 90, COR.grama_magica, MAT.Grass)
	local camadas = { { 6, 80 }, { 8, 62 }, { 10, 42 }, { 12, 20 } }
	local y = -2
	for i, c in ipairs(camadas) do
		local altura, diametro = c[1], c[2]
		local cor = i % 2 == 0 and COR.pedra_escura or COR.pedra
		cilindro(mundo, "Ilha_Pedra", O, Vector3.new(0, y - altura / 2, 0), altura, diametro, cor, MAT.Rock)
		y -= altura
	end
	-- Ilhotas em volta, em alturas diferentes.
	local ilhotas = {
		{ Vector3.new(-70, 18, -30), 18 },
		{ Vector3.new(65, 28, -45), 22 },
		{ Vector3.new(55, 10, 50), 14 },
		{ Vector3.new(-60, 34, 45), 16 },
	}
	for i, ilhota in ipairs(ilhotas) do
		local centro, d = ilhota[1], ilhota[2]
		cilindro(mundo, "Ilhota_" .. i, O, centro, 2, d, COR.grama_magica, MAT.Grass)
		cilindro(mundo, "Ilhota_Pedra_" .. i, O, centro - Vector3.new(0, 4, 0), 6, d * 0.7, COR.pedra, MAT.Rock)
	end
	-- Arena de luta (desenho no chão), para as lutas "épicas".
	cilindro(mundo, "Arena", O, Vector3.new(0, 0.05, 0), 0.1, 34, rgb(210, 200, 170), MAT.Sandstone)
	cilindro(mundo, "Arena_Borda", O, Vector3.new(0, 0.04, 0), 0.08, 36, rgb(170, 156, 126), MAT.Sandstone)

	-- Tochas em volta da arena, com luz quente que fica mais forte à noite.
	for i = 0, 3 do
		local a = math.rad(45 + 90 * i)
		local x, z = 19.5 * math.cos(a), 19.5 * math.sin(a)
		lugar(lugares, "Tocha_" .. (i + 1), O, Vector3.new(x, 2.5, z), Vector3.new(1.6, 5, 1.6), "Tocha")
		lampada(mundo, "Luz_Tocha_" .. (i + 1), O, Vector3.new(x, 5.6, z), rgb(255, 170, 90), 1.4, 18, "Tocha")
	end
	lugar(lugares, "Arvore_Ilha_1", O, Vector3.new(-34, 14, -10), Vector3.new(14, 28, 14), "ArvoreClassica")
	lugar(lugares, "Arvore_Ilha_2", O, Vector3.new(32, 14, 24), Vector3.new(14, 28, 14), "ArvoreClassica")
	lugar(lugares, "Arvore_Ilha_3", O, Vector3.new(-10, 12, -36), Vector3.new(12, 24, 12), "ArvoreClassica")
	lugar(lugares, "Pedra_1", O, Vector3.new(20, 2.5, -34), Vector3.new(6, 5, 6), "Pedra", 30)
	lugar(lugares, "Pedra_2", O, Vector3.new(-38, 3, 20), Vector3.new(8, 6, 8), "Pedra", 110)
	lugar(lugares, "Pedra_3", O, Vector3.new(38, 2, -6), Vector3.new(5, 4, 5), "Pedra", 200)
	lugar(lugares, "Pedra_4", O, Vector3.new(4, 1.5, 38), Vector3.new(4, 3, 4), "Pedra", 300)
	lugar(lugares, "Flores_1", O, Vector3.new(-20, 1.25, 30), Vector3.new(8, 2.5, 8), "Flores")
	lugar(lugares, "Flores_2", O, Vector3.new(26, 1.25, -10), Vector3.new(6, 2.5, 6), "Flores")
	lugar(lugares, "Flores_3", O, Vector3.new(-30, 1.25, 0), Vector3.new(6, 2.5, 6), "Flores")
	lugar(lugares, "Flores_4", O, Vector3.new(10, 1.25, -28), Vector3.new(6, 2.5, 6), "Flores")
	lugar(lugares, "Poco", O, Vector3.new(16, 4, 30), Vector3.new(8, 8, 8), "Poco")
	lugar(lugares, "Cristal_1", O, Vector3.new(-24, 6, -24), Vector3.new(5, 12, 5), "Cristal")
	lugar(lugares, "Cristal_2", O, Vector3.new(28, 5, -22), Vector3.new(4, 10, 4), "Cristal")
	lugar(lugares, "Arvore_Magica", O, Vector3.new(-30, 12, 18), Vector3.new(14, 24, 14), "ArvoreMagica")
	lugar(lugares, "Castelo_Longe", O, Vector3.new(65, 45, -45), Vector3.new(20, 30, 20), "Castelo")

	ator(marcas, "Arena_Heroi", O, Vector3.new(-8, 0.2, 0), Vector3.new(8, 0.2, 0))
	ator(marcas, "Arena_Rival", O, Vector3.new(8, 0.2, 0), Vector3.new(-8, 0.2, 0))

	camera(marcas, "Arena_Lado", O, Vector3.new(0, 4, 26), Vector3.new(0, 4, 0), 55)
	camera(marcas, "Arena_DeBaixo", O, Vector3.new(-14, 1.5, 6), Vector3.new(-6, 6, 0), 90)
	camera(marcas, "Ilha_Aberto", O, Vector3.new(0, 30, 110), Vector3.new(0, 0, 0), 60)
	return mundo
end

---------------------------------------------------------------------------
-- Estúdio de fundo infinito (closes, reações, efeitos)
---------------------------------------------------------------------------

local function construirEstudio(pai, O, marcas)
	local estudio = pasta("Estudio", pai)
	estudio:SetAttribute("Fundo", true)
	local LARG = 60
	local R = 8 -- raio da curva entre o chão e a parede
	local L = 10 -- o chão reto vai de z = -L até z = 30
	local ALTO = 40

	caixa(estudio, "Fundo_Chao", O, -LARG / 2, LARG / 2, -1, 0, -L, 30, COR.fundo, MAT.SmoothPlastic)
	caixa(estudio, "Fundo_Parede", O, -LARG / 2, LARG / 2, R, ALTO, -L - R - 1, -L - R, COR.fundo, MAT.SmoothPlastic)

	-- Curva: 8 faixas num quarto de círculo, para não haver canto (o fundo parece infinito na câmera).
	local C = O + Vector3.new(0, R, -L)
	local SEG = 8
	for i = 0, SEG - 1 do
		local a0 = math.rad(90 * i / SEG)
		local a1 = math.rad(90 * (i + 1) / SEG)
		local p0 = C + Vector3.new(0, -R * math.cos(a0), -R * math.sin(a0))
		local p1 = C + Vector3.new(0, -R * math.cos(a1), -R * math.sin(a1))
		local meio = (p0 + p1) / 2
		local tangente = (p1 - p0).Unit
		local normal = (C - meio).Unit
		local centro = meio - normal * 0.5
		local cf = CFrame.lookAt(centro, centro + tangente, normal)
		bloco("Fundo_Curva", Vector3.new(LARG, 1, (p1 - p0).Magnitude + 0.15), cf, COR.fundo, MAT.SmoothPlastic, estudio)
	end

	local luzes = pasta("Luzes", estudio)
	lampada(luzes, "Luz_Chave", O, Vector3.new(-14, 16, 14), rgb(255, 246, 236), 1.4, 40, "Estudio")
	lampada(luzes, "Luz_Preenchimento", O, Vector3.new(16, 12, 12), rgb(236, 242, 255), 0.7, 40, "Estudio")
	lampada(luzes, "Luz_Contra", O, Vector3.new(0, 14, -6), rgb(255, 255, 255), 0.6, 26, "Estudio")

	ator(marcas, "Estudio_Centro", O, Vector3.new(0, 0.1, 4), Vector3.new(0, 0.1, 30))
	camera(marcas, "Estudio_Close", O, Vector3.new(0, 4.5, 14), Vector3.new(0, 4.5, 4), 45)
	camera(marcas, "Estudio_Medio", O, Vector3.new(0, 5, 22), Vector3.new(0, 3, 4), 55)
	camera(marcas, "Estudio_GrandeAngular", O, Vector3.new(1, 4, 8.5), Vector3.new(0, 4.5, 4), 100)
	return estudio
end

---------------------------------------------------------------------------
-- Bastidor: onde o avatar nasce no Play, fechado e longe das cenas
---------------------------------------------------------------------------

local function construirBastidor(pai, O)
	local bastidor = pasta("Bastidor", pai)
	local cinza = rgb(90, 90, 96)
	caixa(bastidor, "Chao", O, -10, 10, -1, 0, -10, 10, cinza, MAT.Concrete)
	caixa(bastidor, "Teto", O, -10, 10, 12, 13, -10, 10, cinza, MAT.Concrete)
	caixa(bastidor, "Parede_N", O, -10, 10, 0, 12, -11, -10, cinza, MAT.Concrete)
	caixa(bastidor, "Parede_S", O, -10, 10, 0, 12, 10, 11, cinza, MAT.Concrete)
	caixa(bastidor, "Parede_L", O, -11, -10, 0, 12, -10, 10, cinza, MAT.Concrete)
	caixa(bastidor, "Parede_O", O, 10, 11, 0, 12, -10, 10, cinza, MAT.Concrete)
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "Spawn_Bastidor"
	spawn.Anchored = true
	spawn.Neutral = true
	spawn.Size = Vector3.new(6, 1, 6)
	spawn.CFrame = CFrame.new(O + Vector3.new(0, 0.5, 0))
	spawn.Color = cinza
	spawn.Material = MAT.Concrete
	spawn.Parent = bastidor
	lampada(bastidor, "Luz_Bastidor", O, Vector3.new(0, 10, 0), rgb(255, 255, 255), 1, 24, "Estudio")
	return bastidor
end

---------------------------------------------------------------------------
-- Objetos da loja: carregar, limpar, encaixar
---------------------------------------------------------------------------

-- Classes que nunca entram no cenário. (IsA com um nome que o Roblox não conhece só dá false.)
local INDESEJADOS = {
	"LuaSourceContainer", "RemoteEvent", "RemoteFunction", "UnreliableRemoteEvent", "BindableEvent", "BindableFunction",
	"ProximityPrompt", "ClickDetector", "Sound", "BackpackItem", "Humanoid", "Light", "ParticleEmitter", "Fire", "Smoke",
	"Sparkles", "Trail", "Beam", "LayerCollector", "JointInstance", "Constraint", "BodyMover", "ForceField", "Explosion",
	"Camera",
}
-- As únicas classes que um objeto de cenário pode ter: formas, pintura e os grupos que as guardam.
local MANTIDOS = { "BasePart", "Model", "Folder", "DataModelMesh", "Decal", "SurfaceAppearance", "Attachment" }

local function eDe(inst, lista)
	for _, classe in ipairs(lista) do
		if inst:IsA(classe) then
			return true
		end
	end
	return false
end

-- Deixa "raiz" só como cenário e devolve quantas peças sobraram.
local function limpar(raiz, sombra)
	for _, d in ipairs(raiz:GetDescendants()) do
		pcall(function()
			if eDe(d, INDESEJADOS) or not eDe(d, MANTIDOS) then
				d:Destroy()
				return
			end
			if d:IsA("BasePart") then
				if d:IsA("Seat") or d:IsA("VehicleSeat") then
					d.Disabled = true
				elseif d:IsA("SpawnLocation") then
					d.Enabled = false
				end
				d.Anchored = true
				d.CanCollide = false
				d.CanQuery = false
				d.CanTouch = false
				d.Massless = true
				if d.Material == MAT.Neon then
					d.Material = MAT.SmoothPlastic -- luz contida: nada de neon
				end
				if sombra == false then
					d.CastShadow = false
				end
			end
		end)
	end
	local n = 0
	for _, d in ipairs(raiz:GetDescendants()) do
		if d:IsA("BasePart") then
			n += 1
		end
	end
	return n
end

-- A caixa, nos eixos do mundo, que contém todas as peças de "raiz".
local function limites(raiz)
	local baixo = Vector3.new(math.huge, math.huge, math.huge)
	local alto = Vector3.new(-math.huge, -math.huge, -math.huge)
	for _, d in ipairs(raiz:GetDescendants()) do
		if d:IsA("BasePart") then
			local cf, meio = d.CFrame, d.Size / 2
			local r, u, l = cf.RightVector, cf.UpVector, cf.LookVector
			local alcance = Vector3.new(
				math.abs(r.X) * meio.X + math.abs(u.X) * meio.Y + math.abs(l.X) * meio.Z,
				math.abs(r.Y) * meio.X + math.abs(u.Y) * meio.Y + math.abs(l.Y) * meio.Z,
				math.abs(r.Z) * meio.X + math.abs(u.Z) * meio.Y + math.abs(l.Z) * meio.Z
			)
			baixo = baixo:Min(cf.Position - alcance)
			alto = alto:Max(cf.Position + alcance)
		end
	end
	return baixo, alto
end

local function pastaCache()
	return ServerStorage:FindFirstChild(PASTA_CACHE) or pasta(PASTA_CACHE, ServerStorage)
end

local pacotes = {} -- número -> pacote carregado (ou false, se falhou nesta rodada)
local moldes = {} -- chave -> molde limpo e medido (ou false)

-- Carrega um modelo da loja pelo número. O que já foi baixado fica em ServerStorage.BloxAnimator_Cache.
local function carregar(asset)
	if pacotes[asset] ~= nil then
		return pacotes[asset] or nil
	end
	local nome = "Pacote_" .. asset
	local raiz = pastaCache():FindFirstChild(nome)
	local motivo = nil
	if not raiz then
		local ok, resultado = pcall(function()
			return InsertService:LoadAsset(asset)
		end)
		if ok and resultado then
			raiz = resultado
		else
			motivo = resultado
			-- Segundo caminho, que funciona na Command Bar para modelos grátis.
			local ok2, objetos = pcall(function()
				return game:GetObjects("rbxassetid://" .. asset)
			end)
			if ok2 and type(objetos) == "table" and #objetos > 0 then
				raiz = Instance.new("Model")
				for _, o in ipairs(objetos) do
					o.Parent = raiz
				end
			end
		end
		if raiz then
			raiz.Name = nome
			raiz.Parent = pastaCache()
		end
	end
	pacotes[asset] = raiz or false
	if not raiz then
		warn(("BloxAnimator: o modelo %d da loja não carregou (%s)."):format(asset, tostring(motivo)))
	end
	return raiz
end

-- Acha a peça "nome" dentro de um pacote (o nome da peça termina com ele). Sem nome: o modelo inteiro.
local function acharPeca(raiz, nome)
	if not nome then
		for _, filho in ipairs(raiz:GetChildren()) do
			if filho:IsA("Model") or filho:IsA("BasePart") or filho:IsA("Folder") then
				return filho
			end
		end
		return nil
	end
	local parecido = nil
	for _, d in ipairs(raiz:GetDescendants()) do
		if d:IsA("Model") or d:IsA("BasePart") then
			if d.Name == nome then
				return d
			end
			if not parecido and d.Name:sub(-#nome) == nome then
				parecido = d
			end
		end
	end
	return parecido
end

-- Procura nos pacotes já carregados uma peça cujo nome tenha uma das palavras (ex.: "SM_Prop_Sofa_01" tem "sofa").
local function procurarNosPacotes(palavras)
	local quer = {}
	for _, p in ipairs(palavras) do
		quer[p:lower()] = true
	end
	for _, raiz in pairs(pacotes) do
		if raiz then
			for _, d in ipairs(raiz:GetDescendants()) do
				if d:IsA("Model") or d:IsA("MeshPart") then
					for palavra in d.Name:lower():gmatch("%a+") do
						if quer[palavra] then
							return d
						end
					end
				end
			end
		end
	end
	return nil
end

-- Cópia limpa de "original", embrulhada num Model cujo pivô fica no chão, no meio da base (ou no pé, se dado).
local function fazerMolde(original, chave, pe, sombra)
	if moldes[chave] ~= nil then
		return moldes[chave] or nil
	end
	local molde = nil
	local ok, erro = pcall(function()
		local embrulho = Instance.new("Model")
		embrulho.Name = chave
		local copia = original:Clone()
		copia.Parent = embrulho
		local pecas = limpar(embrulho, sombra)
		if pecas == 0 then
			embrulho:Destroy()
			return
		end
		if pecas > MAX_PECAS then
			warn(("BloxAnimator: %s tem %d peças (máximo %d) e ficou de fora."):format(original.Name, pecas, MAX_PECAS))
			embrulho:Destroy()
			return
		end
		local baixo, alto = limites(embrulho)
		local d = pe or Vector3.zero
		embrulho.WorldPivot = CFrame.new((baixo.X + alto.X) / 2 + d.X, baixo.Y, (baixo.Z + alto.Z) / 2 + d.Z)
		local giro = original:GetAttribute("Giro")
		molde = {
			modelo = embrulho,
			tamanho = alto - baixo,
			giro = typeof(giro) == "number" and giro or 0,
			manter = original:GetAttribute("ManterTamanho") == true,
		}
	end)
	if not ok then
		warn(("BloxAnimator: %s não pôde ser preparado: %s"):format(tostring(original), tostring(erro)))
	end
	moldes[chave] = molde or false
	return molde
end

-- Todos os moldes de um tipo, na ordem de preferência: os seus, os da conta Roblox, os achados pelo nome.
local function moldesDe(tipo)
	local def = OBJETOS[tipo] or {}
	local lista = {}

	local seus = ServerStorage:FindFirstChild(PASTA_MODELOS)
	local doTipo = seus and seus:FindFirstChild(tipo)
	if doTipo then
		local itens = doTipo:IsA("Folder") and doTipo:GetChildren() or { doTipo }
		table.sort(itens, function(a, b)
			return a.Name < b.Name
		end)
		for _, item in ipairs(itens) do
			local m = fazerMolde(item, "Seu_" .. item:GetFullName(), nil, def.sombra)
			if m then
				table.insert(lista, m)
			end
		end
		if #lista > 0 then
			return lista, "seu"
		end
	end

	for _, f in ipairs(def.fontes or {}) do
		local raiz = carregar(f.asset)
		local original = raiz and acharPeca(raiz, f.nome)
		if original then
			local m = fazerMolde(original, f.asset .. ":" .. (f.nome or ""), f.pe, def.sombra)
			if m then
				table.insert(lista, m)
			end
		elseif raiz then
			warn(("BloxAnimator: a peça %s não está no modelo %d."):format(tostring(f.nome), f.asset))
		end
	end
	if #lista > 0 then
		return lista, "loja"
	end

	if def.procura and #def.procura > 0 then
		local achado = procurarNosPacotes(def.procura)
		local m = achado and fazerMolde(achado, "Achado_" .. achado:GetFullName(), nil, def.sombra)
		if m then
			return { m }, "loja"
		end
	end
	return lista, nil
end

-- Uma cópia do molde em pé dentro da caixa do lugar, do maior tamanho que cabe nela sem deformar.
local function encaixar(molde, caixaLugar)
	local m = molde.modelo:Clone()
	local t, b = molde.tamanho, caixaLugar.Size
	local giro = molde.giro
	local tX, tZ = t.X, t.Z
	-- Se o lado comprido do modelo não estiver no mesmo eixo que o da caixa, vira 90°.
	if math.abs(b.X - b.Z) > 0.1 and math.abs(tX - tZ) > 0.1 and (b.X > b.Z) ~= (tX > tZ) then
		giro += 90
		tX, tZ = tZ, tX
	end
	if not molde.manter then
		local escala = math.huge
		if t.Y > 0.05 then
			escala = math.min(escala, b.Y / t.Y)
		end
		if tX > 0.05 then
			escala = math.min(escala, b.X / tX)
		end
		if tZ > 0.05 then
			escala = math.min(escala, b.Z / tZ)
		end
		if escala < math.huge and math.abs(escala - 1) > 0.001 then
			pcall(function()
				m:ScaleTo(escala)
			end)
		end
	end
	local chao = caixaLugar.CFrame * CFrame.new(0, -b.Y / 2, 0)
	m:PivotTo(chao * CFrame.Angles(0, math.rad(giro), 0))
	return m
end

-- Coloca os objetos em todos os lugares. Rode de novo depois de guardar modelos em ServerStorage.BloxAnimator_Modelos.
function M.Mobiliar()
	local mapa = workspace:FindFirstChild(PASTA_MAPA)
	local lugares = mapa and mapa:FindFirstChild("Lugares")
	if not lugares then
		warn("BloxAnimator: construa o mapa primeiro (Construir).")
		return
	end
	local velho = mapa:FindFirstChild("Objetos")
	if velho then
		velho:Destroy()
	end
	local objetos = pasta("Objetos", mapa)
	pacotes, moldes = {}, {}
	carregar(SYNTY) -- o pacote do bairro também serve para procurar os tipos sem modelo conferido

	local porTipo, vez = {}, {}
	local conta = { seu = 0, loja = 0, vazio = 0 }
	local faltam = {}
	local lista = lugares:GetChildren()
	table.sort(lista, function(a, b)
		return a.Name < b.Name
	end)
	for _, caixaLugar in ipairs(lista) do
		local tipo = caixaLugar:GetAttribute("Tipo")
		if tipo then
			local entrada = porTipo[tipo]
			if not entrada then
				local ms, origem = moldesDe(tipo)
				entrada = { moldes = ms, origem = origem }
				porTipo[tipo] = entrada
			end
			local colocado = false
			if #entrada.moldes > 0 then
				vez[tipo] = (vez[tipo] or 0) % #entrada.moldes + 1
				local ok, m = pcall(encaixar, entrada.moldes[vez[tipo]], caixaLugar)
				if ok and m then
					m.Name = caixaLugar.Name:sub(7)
					m:SetAttribute("Tipo", tipo)
					m.Parent = objetos
					colocado = true
					conta[entrada.origem] += 1
				end
			end
			caixaLugar:SetAttribute("Preenchido", colocado)
			caixaLugar.Transparency = colocado and 1 or 0.7
			if not colocado then
				conta.vazio += 1
				faltam[tipo] = caixaLugar:GetAttribute("Loja")
			end
		end
	end

	print(("BloxAnimator: %d objetos da conta Roblox, %d seus, %d lugares ainda vazios (caixa azul)."):format(conta.loja, conta.seu, conta.vazio))
	local nomes = {}
	for tipo, busca in pairs(faltam) do
		table.insert(nomes, ("%s (\"%s\")"):format(tipo, busca))
	end
	table.sort(nomes)
	if #nomes > 0 then
		print("Para preencher, escolha na Toolbox e guarde em ServerStorage." .. PASTA_MODELOS .. ".<Tipo>: " .. table.concat(nomes, ", "))
	end
	return objetos
end

---------------------------------------------------------------------------
-- Luz e clima
---------------------------------------------------------------------------

-- O clima "dia_quente" usa os números aprovados no rea-devtest (Server/World/LightingSetup.luau, 12/2026: o meio-termo
-- entre "fraco demais" e "forte demais"): branco ao sol não estoura, rosto na sombra continua legível, só lâmpada
-- tem brilho, o fundo fica um pouco mais claro que a frente. Mexa num número de cada vez, em passos pequenos.
-- luzes: quanto cada grupo de luz acende (0 = apagado): Casa (teto dos cômodos), Rua (postes e arandela),
-- Tocha (imaginação), Estudio (estúdio e bastidor).
local CLIMAS = {
	dia_quente = {
		ClockTime = 14.6,
		Brightness = 2.1,
		Exposicao = -0.05,
		Ambient = rgb(92, 90, 94),
		OutdoorAmbient = rgb(142, 142, 148),
		CorTopo = rgb(255, 244, 228),
		Tint = rgb(255, 250, 244),
		Saturation = 0.1,
		Contrast = 0.07,
		Densidade = 0.25,
		Haze = 0.55,
		Glare = 0.1,
		AtmosferaCor = rgb(240, 232, 220),
		Decaimento = rgb(120, 164, 224),
		Raios = 0.035,
		Nuvens = 0.55,
		luzes = { Casa = 0.8, Rua = 0, Tocha = 0.6 },
	},
	madrugada_azul = {
		ClockTime = 6.1,
		Brightness = 1.2,
		Exposicao = 0,
		Ambient = rgb(70, 78, 104),
		OutdoorAmbient = rgb(96, 110, 146),
		CorTopo = rgb(255, 210, 186),
		Tint = rgb(226, 232, 255),
		Saturation = 0,
		Contrast = 0.06,
		Densidade = 0.32,
		Haze = 1.2,
		Glare = 0.3,
		AtmosferaCor = rgb(196, 204, 232),
		Decaimento = rgb(110, 130, 190),
		Raios = 0.06,
		Nuvens = 0.45,
		luzes = { Casa = 0.9, Rua = 1, Tocha = 1 },
	},
	noite_roxa = {
		ClockTime = 21.5,
		Brightness = 0.8,
		Exposicao = 0.2,
		Ambient = rgb(78, 64, 104),
		OutdoorAmbient = rgb(92, 74, 128),
		CorTopo = rgb(200, 190, 255),
		Tint = rgb(236, 222, 255),
		Saturation = 0.05,
		Contrast = 0.08,
		Densidade = 0.3,
		Haze = 0.4,
		Glare = 0,
		AtmosferaCor = rgb(120, 90, 160),
		Decaimento = rgb(60, 40, 110),
		Raios = 0,
		Nuvens = 0.35,
		luzes = { Casa = 1.3, Rua = 1.3, Tocha = 1.3 },
	},
	imaginacao = {
		ClockTime = 16.8,
		Brightness = 2.3,
		Exposicao = 0,
		Ambient = rgb(104, 90, 116),
		OutdoorAmbient = rgb(156, 128, 172),
		CorTopo = rgb(255, 226, 200),
		Tint = rgb(255, 240, 250),
		Saturation = 0.18,
		Contrast = 0.08,
		Densidade = 0.3,
		Haze = 0.9,
		Glare = 0.25,
		AtmosferaCor = rgb(240, 200, 230),
		Decaimento = rgb(150, 120, 220),
		Raios = 0.06,
		Nuvens = 0.6,
		luzes = { Casa = 0.8, Rua = 0, Tocha = 1 },
	},
	estudio = {
		ClockTime = 12,
		Brightness = 1.5,
		Exposicao = 0,
		Ambient = rgb(120, 120, 120),
		OutdoorAmbient = rgb(128, 128, 128),
		CorTopo = rgb(255, 255, 255),
		Tint = rgb(255, 255, 255),
		Saturation = 0,
		Contrast = 0.04,
		Densidade = 0.2,
		Haze = 0,
		Glare = 0,
		AtmosferaCor = rgb(220, 220, 220),
		Decaimento = rgb(220, 220, 220),
		Raios = 0,
		Nuvens = 0.3,
		luzes = { Casa = 0.8, Rua = 0, Tocha = 0.6 },
	},
}
M.Climas = CLIMAS

local function efeito(classe, nome)
	local e = Lighting:FindFirstChild(nome)
	if not e then
		e = Instance.new(classe)
		e.Name = nome
		e.Parent = Lighting
	end
	return e
end

-- Acende e apaga as luzes do mapa conforme o clima (atributos Grupo e Brilho de cada ponto de luz).
local function ajustarLuzes(fatores)
	local mapa = workspace:FindFirstChild(PASTA_MAPA)
	if not mapa then
		return
	end
	for _, p in ipairs(mapa:GetDescendants()) do
		local grupo = p:IsA("BasePart") and p:GetAttribute("Grupo")
		if grupo then
			local f = fatores[grupo]
			if f == nil then
				f = 1
			end
			local base = p:GetAttribute("Brilho") or 1
			for _, l in ipairs(p:GetChildren()) do
				if l:IsA("Light") then
					l.Brightness = base * f
					l.Enabled = f > 0
				end
			end
		end
	end
end

-- Aplica um clima: "dia_quente", "madrugada_azul", "noite_roxa", "imaginacao" ou "estudio".
function M.Clima(nome)
	local c = CLIMAS[nome]
	assert(c, "Clima desconhecido: " .. tostring(nome))
	-- Iluminação: no Studio atual, "Technology" saiu (não aparece mais nas Propriedades). O equivalente ao antigo "Future"
	-- é LightingStyle = Realistic com PrioritizeLightingQuality ligado (conferido em 14/12/2026). O Technology fica só
	-- como reserva para Studio antigo; os dois podem ser recusados pelo contexto, por isso o pcall.
	pcall(function()
		Lighting.LightingStyle = Enum.LightingStyle.Realistic
		Lighting.PrioritizeLightingQuality = true
	end)
	pcall(function()
		Lighting.Technology = Enum.Technology.Future
	end)
	-- O place novo (File → New → Baseplate) já vem com Atmosphere, Bloom, SunRays e DepthOfField. Eles somam com os
	-- nossos (duas atmosferas brigam, dois blooms estouram o branco): ficam só os "BA_".
	for _, nomePadrao in ipairs({ "Atmosphere", "Bloom", "SunRays", "DepthOfField" }) do
		local padrao = Lighting:FindFirstChild(nomePadrao)
		if padrao and (padrao:IsA("PostEffect") or padrao:IsA("Atmosphere")) then
			padrao:Destroy()
		end
	end
	Lighting.ClockTime = c.ClockTime
	Lighting.GeographicLatitude = 28
	Lighting.Brightness = c.Brightness
	Lighting.Ambient = c.Ambient
	Lighting.OutdoorAmbient = c.OutdoorAmbient
	Lighting.ColorShift_Top = c.CorTopo
	Lighting.ColorShift_Bottom = rgb(0, 0, 0)
	Lighting.GlobalShadows = true
	Lighting.EnvironmentDiffuseScale = 0.5
	Lighting.EnvironmentSpecularScale = 0.4
	Lighting.ExposureCompensation = c.Exposicao
	pcall(function()
		Lighting.ShadowSoftness = 0.25
	end)

	local cor = efeito("ColorCorrectionEffect", "BA_Cor")
	cor.TintColor = c.Tint
	cor.Saturation = c.Saturation
	cor.Contrast = c.Contrast
	cor.Brightness = 0

	-- Brilho só nas lâmpadas: limite alto (parede clara não brilha), intensidade baixa.
	local bloom = efeito("BloomEffect", "BA_Bloom")
	bloom.Intensity = 0.25
	bloom.Size = 18
	bloom.Threshold = 1.8

	local raios = efeito("SunRaysEffect", "BA_Raios")
	raios.Intensity = c.Raios
	raios.Spread = 0.5
	raios.Enabled = c.Raios > 0

	local atmosfera = efeito("Atmosphere", "BA_Atmosfera")
	atmosfera.Density = c.Densidade
	atmosfera.Offset = 0.1
	atmosfera.Color = c.AtmosferaCor
	atmosfera.Decay = c.Decaimento
	atmosfera.Glare = c.Glare
	atmosfera.Haze = c.Haze

	-- Desfoque de fundo: desligado; o diretor de cena liga nos closes.
	local profundidade = efeito("DepthOfFieldEffect", "BA_Profundidade")
	profundidade.Enabled = false
	profundidade.FarIntensity = 0.35
	profundidade.NearIntensity = 0
	profundidade.FocusDistance = 12
	profundidade.InFocusRadius = 8

	-- Céu com sol e estrelas (um céu que você colocou à mão é mantido) e nuvens de verdade.
	local ceu = Lighting:FindFirstChildOfClass("Sky")
	if not ceu then
		ceu = Instance.new("Sky")
		ceu.Name = "BA_Ceu"
		ceu.Parent = Lighting
	end
	ceu.CelestialBodiesShown = true
	ceu.SunAngularSize = 21
	ceu.MoonAngularSize = 9
	ceu.StarCount = 3000
	pcall(function()
		local terreno = workspace.Terrain
		local nuvens = terreno:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
		nuvens.Cover = c.Nuvens
		nuvens.Density = 0.7
		nuvens.Color = rgb(255, 255, 255)
		nuvens.Enabled = nome ~= "estudio"
		nuvens.Parent = terreno
	end)

	ajustarLuzes(c.luzes)
end

-- Mostra ou esconde as caixas azuis dos lugares ainda vazios (esconder antes de gravar).
function M.MostrarLugares(mostrar)
	local mapa = workspace:FindFirstChild(PASTA_MAPA)
	if not mapa then
		return
	end
	for _, p in ipairs(mapa:GetDescendants()) do
		if p:IsA("BasePart") and p.Name:sub(1, 6) == "Lugar_" then
			local vazio = not p:GetAttribute("Preenchido")
			p.Transparency = (mostrar and vazio) and 0.7 or 1
		end
	end
end

-- Troca a cor do estúdio de fundo infinito (ex.: Color3.fromRGB(255, 220, 120) para um fundo amarelo).
function M.CorDoEstudio(cor)
	local mapa = workspace:FindFirstChild(PASTA_MAPA)
	local estudio = mapa and mapa:FindFirstChild("Estudio")
	if not estudio then
		return
	end
	for _, p in ipairs(estudio:GetChildren()) do
		if p:IsA("BasePart") and p.Name:sub(1, 6) == "Fundo_" then
			p.Color = cor
		end
	end
end

---------------------------------------------------------------------------
-- Construir tudo
---------------------------------------------------------------------------

function M.Construir()
	pcall(function()
		ChangeHistoryService:SetWaypoint("Antes do mapa BloxAnimator")
	end)

	local antigo = workspace:FindFirstChild(PASTA_MAPA)
	if antigo then
		antigo:Destroy()
	end
	if not workspace:FindFirstChild(PASTA_MOVEIS) then
		pasta(PASTA_MOVEIS, workspace)
	end

	local mapa = pasta(PASTA_MAPA, workspace)
	local marcas = pasta("Marcas", mapa)
	local lugares = pasta("Lugares", mapa)

	local bairro = pasta("Bairro", mapa)
	construirCasa(bairro, ORIGEM.Bairro, marcas, lugares)
	construirQuintalERua(bairro, ORIGEM.Bairro, marcas, lugares)
	construirEscola(mapa, ORIGEM.Escola, marcas, lugares)
	construirImaginacao(mapa, ORIGEM.Imaginacao, marcas, lugares)
	construirEstudio(mapa, ORIGEM.Estudio, marcas)
	construirBastidor(mapa, ORIGEM.Bastidor)

	local pecas = 0
	for _, d in ipairs(mapa:GetDescendants()) do
		if d:IsA("BasePart") then
			pecas += 1
		end
	end
	print(("BloxAnimator: estrutura com %d peças, %d marcas e %d lugares de objetos."):format(pecas, #marcas:GetChildren(), #lugares:GetChildren()))

	-- Objetos da loja (pode levar alguns segundos na primeira vez: os pacotes são baixados).
	local ok, erro = pcall(M.Mobiliar)
	if not ok then
		warn("BloxAnimator: os objetos da loja não puderam ser colocados: " .. tostring(erro))
	end

	M.Clima("dia_quente")

	-- A câmera do Studio vai para a fachada da casa.
	local fachada = marcas:FindFirstChild("Camera_Casa_Fachada")
	if fachada and workspace.CurrentCamera then
		workspace.CurrentCamera.CFrame = fachada.CFrame
	end

	pcall(function()
		ChangeHistoryService:SetWaypoint("Mapa BloxAnimator construído")
	end)
	print("O que você colocar à mão vai na pasta " .. PASTA_MOVEIS .. " (nunca é apagada). Guia: docs/07-mapa-de-animacao.md")
	return mapa
end

-- Na Command Bar não existe "script": constrói direto. Como ModuleScript, só devolve as funções.
if typeof(script) ~= "Instance" or not script:IsA("ModuleScript") then
	M.Construir()
end

return M
