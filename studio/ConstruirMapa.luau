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
--   * Bairro: casa dos Blitz com 2 andares, quintal, rua com postes, árvores e carros, prédios ao longe.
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
	-- A fachada também é o lado de dentro das paredes de fora: a sala usa a mesma cor para não ficar com duas paredes
	-- de tons diferentes no mesmo plano.
	fachada = rgb(242, 232, 214),
	sala = rgb(242, 232, 214),
	cozinha = rgb(205, 232, 215),
	hall = rgb(228, 220, 238),
	quartoZuko = rgb(215, 235, 190),
	quartoVexa = rgb(190, 215, 225),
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
	Poltrona = { loja = "armchair", procura = { "armchair" } },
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
	-- Sem sombra: a luminária fica entre a luz e o teto, e a sombra dela deixava o teto cinza-escuro.
	disco.CastShadow = false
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
-- Para onde um móvel olha. A frente de um móvel é o seu -Z local (como o LookVector do Roblox).
local GIRO = { ["-z"] = 0, ["+z"] = 180, ["+x"] = -90, ["-x"] = 90 }

-- giro: graus, ou a frente ("-z", "+z", "-x", "+x"). Com a frente, o tamanho é medido no próprio móvel (x = largura,
-- z = fundo) e o modelo nunca é virado sozinho: fica olhando para onde foi pedido.
local function lugar(pai, nome, O, centro, tamanho, tipo, giro)
	local def = OBJETOS[tipo]
	assert(def, "Tipo de objeto desconhecido: " .. tostring(tipo))
	local frente = type(giro) == "string" and giro or nil
	local graus = frente and assert(GIRO[frente], "Frente desconhecida: " .. frente) or giro or 0
	local cf = CFrame.new(O + centro) * CFrame.Angles(0, math.rad(graus), 0)
	local p = semToque(bloco("Lugar_" .. nome, tamanho, cf, COR.lugar, MAT.SmoothPlastic, pai))
	p.Transparency = 0.7
	p:SetAttribute("Tipo", tipo)
	p:SetAttribute("Loja", def.loja)
	if frente then
		p:SetAttribute("Frente", frente)
	end
	return p
end

---------------------------------------------------------------------------
-- Móveis e enfeites feitos de peças (não dependem da loja: ficam sempre do tamanho e do lado certos)
---------------------------------------------------------------------------

-- Começa um móvel em "pos" (no chão), olhando para "frente". Devolve o Model e funções para pôr peças em medidas
-- locais: x de um lado ao outro, y para cima a partir do chão, z para trás (o -z é a frente do móvel).
-- Móvel de parede: "pos" fica na face de dentro da parede e o móvel ocupa z de -fundo até 0.
local function movel(pai, nome, O, pos, frente)
	local m = Instance.new("Model")
	m.Name = nome
	m.Parent = pai
	local base = CFrame.new(O + pos) * CFrame.Angles(0, math.rad(GIRO[frente] or 0), 0)
	local function p(nomeP, x0, x1, y0, y1, z0, z1, cor, material)
		local tam = Vector3.new(math.abs(x1 - x0), math.abs(y1 - y0), math.abs(z1 - z0))
		return bloco(nomeP, tam, base * CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), cor, material, m)
	end
	-- Cilindro em pé (eixo y), deitado de frente (eixo z, deitado = true) ou deitado de lado (eixo x, deitado = "x").
	local function cil(nomeP, x, y, z, comprimento, diametro, cor, material, deitado)
		local giroCil = deitado == "x" and CFrame.new()
			or deitado and CFrame.Angles(0, math.rad(90), 0)
			or CFrame.Angles(0, 0, math.rad(90))
		local c = bloco(nomeP, Vector3.new(comprimento, diametro, diametro), base * CFrame.new(x, y, z) * giroCil, cor, material, m)
		c.Shape = Enum.PartType.Cylinder
		return c
	end
	-- Ponto no mundo (relativo a O) para uma posição local: serve para pôr lâmpadas.
	local function ponto(x, y, z)
		return (base * CFrame.new(x, y, z)).Position - O
	end
	return m, p, cil, ponto
end

-- Peças pequenas não seguram ninguém nem fazem sombra pesada.
local function leve(p)
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	return p
end

-- Bola de diâmetro "d" com o centro em "pos" (relativo a O).
local function bola(pai, nome, O, pos, d, cor)
	local b = leve(bloco(nome, Vector3.new(d, d, d), CFrame.new(O + pos), cor, MAT.SmoothPlastic, pai))
	b.Shape = Enum.PartType.Ball
	return b
end

local MADEIRA = rgb(176, 128, 88)
local MADEIRA_ESCURA = rgb(118, 82, 58)
local BRANCO_MOVEL = rgb(244, 240, 232)
local METAL = rgb(150, 152, 158)
local CORES_LIVRO = {
	rgb(200, 72, 60),
	rgb(64, 112, 190),
	rgb(238, 188, 70),
	rgb(84, 160, 104),
	rgb(236, 232, 220),
	rgb(150, 92, 170),
	rgb(238, 132, 64),
	rgb(70, 150, 160),
}

-- Fileira de livros de pé entre x0 e x1, em cima de y, encostados em z = zFundo (fundo do móvel).
local function livros(p, rnd, x0, x1, y, zFrente, zFundo, alturaMax)
	local x = x0
	while x < x1 - 0.2 do
		local e = rnd:NextNumber(0.18, 0.32)
		local h = math.min(alturaMax, rnd:NextNumber(0.85, 1.35))
		leve(p("Livro", x, x + e, y, y + h, zFrente, zFundo, CORES_LIVRO[rnd:NextInteger(1, #CORES_LIVRO)], MAT.SmoothPlastic))
		x += e + 0.03
	end
end

-- Cortina de duas folhas com varão, por dentro de uma janela. "centro": meio da janela no meio da parede, na altura
-- do chão do andar. frente: para dentro do cômodo. base/topo: altura do vão. ate: altura da barra (0.4 = até o chão).
local function cortina(pai, O, centro, frente, largura, base, topo, ate, cor)
	local _, p, cil = movel(pai, "Cortina", O, centro, frente)
	local z = -1.4
	leve(cil("Varao", 0, topo + 0.7, z, largura + 3.4, 0.16, rgb(96, 84, 72), MAT.Metal, "x"))
	for _, ponta in ipairs({ -1, 1 }) do
		leve(cil("Ponteira", ponta * (largura / 2 + 1.75), topo + 0.7, z, 0.25, 0.32, rgb(96, 84, 72), MAT.Metal, "x"))
	end
	for _, lado in ipairs({ -1, 1 }) do
		for i = 0, 3 do
			local xa = lado * (largura / 2 - 0.2 + i * 0.4)
			local dz = (i % 2 == 0) and 0 or 0.14
			local tom = (i % 2 == 0) and cor or cor:Lerp(Color3.new(0, 0, 0), 0.08)
			local a, b = xa, xa + lado * 0.46
			leve(p("Pano", math.min(a, b), math.max(a, b), ate, topo + 0.6, z - 0.12 + dz, z + 0.1 + dz, tom, MAT.Fabric))
		end
	end
end

-- Quadro de parede com um desenho simples (original, feito de peças). "pos": no meio do quadro, na face da parede.
local function quadro(pai, O, pos, frente, largura, altura, estilo)
	local _, p, cil = movel(pai, "Quadro", O, pos, frente)
	local hw, hh = largura / 2, altura / 2
	local moldura = estilo == "foto" and rgb(40, 40, 44) or rgb(196, 150, 96)
	leve(p("Moldura", -hw, hw, -hh, hh, -0.22, 0, moldura, MAT.Wood))
	local function tela(nome, x0, x1, y0, y1, cor, camada)
		local c = camada or 0
		return leve(p(nome, x0, x1, y0, y1, -0.25 - c * 0.02, -0.2, cor, MAT.SmoothPlastic))
	end
	local m = 0.3 -- largura da moldura
	local x0, x1, y0, y1 = -hw + m, hw - m, -hh + m, hh - m
	if estilo == "paisagem" then
		tela("Ceu", x0, x1, y0, y1, rgb(150, 204, 236))
		tela("Morro", x0, (x0 + x1) / 2 + 0.6, y0, y0 + (y1 - y0) * 0.42, rgb(98, 170, 96), 1)
		tela("Morro", (x0 + x1) / 2 - 0.4, x1, y0, y0 + (y1 - y0) * 0.3, rgb(70, 140, 80), 2)
		leve(cil("Sol", x1 - 0.8, y1 - 0.75, -0.3, 0.05, 0.9, rgb(255, 212, 80), MAT.SmoothPlastic, true))
	elseif estilo == "flores" then
		tela("Fundo", x0, x1, y0, y1, rgb(250, 236, 214))
		tela("Vaso", -0.35, 0.35, y0 + 0.1, y0 + 0.9, rgb(70, 112, 170), 1)
		for i, cor in ipairs({ rgb(232, 86, 96), rgb(250, 196, 70), rgb(160, 110, 200) }) do
			local x = (i - 2) * 0.55
			tela("Talo", x - 0.04, x + 0.04, y0 + 0.9, y1 - 0.6, rgb(80, 140, 80), 1)
			leve(cil("Flor", x, y1 - 0.5 - (i % 2) * 0.2, -0.3, 0.05, 0.55, cor, MAT.SmoothPlastic, true))
		end
	elseif estilo == "foto" then
		tela("Fundo", x0, x1, y0, y1, rgb(250, 248, 240))
		local cores = { rgb(236, 170, 90), rgb(120, 170, 220), rgb(240, 140, 160) }
		for i, cor in ipairs(cores) do
			local x = x0 + (x1 - x0) * (i / 4)
			leve(cil("Rosto", x, (y0 + y1) / 2 + 0.25, -0.3, 0.05, 0.45, rgb(250, 214, 170), MAT.SmoothPlastic, true))
			tela("Corpo", x - 0.25, x + 0.25, y0 + 0.15, (y0 + y1) / 2, cor, 1)
		end
	else -- "abstrato"
		tela("Fundo", x0, x1, y0, y1, rgb(244, 238, 226))
		tela("Bloco", x0 + 0.2, (x0 + x1) / 2, (y0 + y1) / 2, y1 - 0.2, rgb(232, 110, 80), 1)
		tela("Bloco", (x0 + x1) / 2 - 0.3, x1 - 0.2, y0 + 0.2, (y0 + y1) / 2 + 0.3, rgb(70, 130, 180), 2)
		leve(cil("Circulo", x1 - 0.9, y1 - 0.8, -0.32, 0.05, 0.9, rgb(250, 200, 70), MAT.SmoothPlastic, true))
	end
end

-- Relógio de parede redondo. "pos": centro, na face da parede.
local function relogio(pai, O, pos, frente)
	local _, p, cil = movel(pai, "Relogio", O, pos, frente)
	leve(cil("Aro", 0, 0, -0.12, 0.24, 2, rgb(60, 60, 66), MAT.SmoothPlastic, true))
	leve(cil("Mostrador", 0, 0, -0.26, 0.05, 1.7, rgb(250, 248, 240), MAT.SmoothPlastic, true))
	leve(p("Ponteiro", -0.04, 0.04, 0, 0.6, -0.31, -0.28, rgb(40, 40, 44)))
	leve(p("Ponteiro", 0, 0.45, -0.04, 0.04, -0.31, -0.28, rgb(40, 40, 44)))
end

-- Tapete retangular com barra, ou redondo. "pos": centro, na altura do piso.
local function tapete(pai, O, pos, largura, fundo, cor, corBarra, redondo)
	local _, p, cil = movel(pai, "Tapete", O, pos, "-z")
	if redondo then
		leve(cil("Tapete", 0, 0.03, 0, 0.06, largura, corBarra, MAT.Fabric))
		leve(cil("Miolo", 0, 0.035, 0, 0.06, largura - 0.8, cor, MAT.Fabric))
		return
	end
	leve(p("Tapete", -largura / 2, largura / 2, 0, 0.06, -fundo / 2, fundo / 2, corBarra, MAT.Fabric))
	leve(p("Miolo", -largura / 2 + 0.45, largura / 2 - 0.45, 0.005, 0.07, -fundo / 2 + 0.45, fundo / 2 - 0.45, cor, MAT.Fabric))
end

-- Lâmpada pequena de móvel (abajur, luminária de chão): acende com as luzes da casa.
local function lampadaMovel(pai, O, pontoMundo, alcance)
	local l = lampada(pai, "Luz_Abajur", O, pontoMundo, rgb(255, 214, 160), 0.7, alcance or 10, "Casa")
	l.PointLight.Shadows = false
	return l
end

-- Abajur de mesa, de pé em "y" (tampo do móvel) na posição local x, z do móvel.
local function abajur(pai, O, cil, ponto, x, y, z, corCupula)
	leve(cil("Base", x, y + 0.08, z, 0.16, 0.6, rgb(220, 214, 200), MAT.SmoothPlastic))
	leve(cil("Haste", x, y + 0.6, z, 1, 0.12, rgb(190, 170, 130), MAT.Metal))
	local c = leve(cil("Cupula", x, y + 1.3, z, 0.75, 0.95, corCupula or rgb(250, 238, 214), MAT.Fabric))
	c.CastShadow = false
	lampadaMovel(pai, O, ponto(x, y + 1.25, z), 9)
end

local function criadoMudo(pai, O, pos, frente, corCupula)
	local _, p, cil, ponto = movel(pai, "CriadoMudo", O, pos, frente)
	p("Corpo", -0.9, 0.9, 0.2, 2, -1.6, 0, MADEIRA)
	for _, x in ipairs({ -0.8, 0.8 }) do
		p("Pe", x - 0.08, x + 0.08, 0, 0.2, -1.5, -1.34, MADEIRA_ESCURA)
		p("Pe", x - 0.08, x + 0.08, 0, 0.2, -0.26, -0.1, MADEIRA_ESCURA)
	end
	p("Gaveta", -0.8, 0.8, 1.15, 1.9, -1.66, -1.6, MADEIRA:Lerp(Color3.new(1, 1, 1), 0.12))
	p("Gaveta", -0.8, 0.8, 0.3, 1.05, -1.66, -1.6, MADEIRA:Lerp(Color3.new(1, 1, 1), 0.12))
	leve(p("Puxador", -0.25, 0.25, 1.48, 1.56, -1.74, -1.66, METAL, MAT.Metal))
	leve(p("Puxador", -0.25, 0.25, 0.64, 0.72, -1.74, -1.66, METAL, MAT.Metal))
	abajur(pai, O, cil, ponto, 0.25, 2, -0.8, corCupula)
end

local function guardaRoupa(pai, O, pos, frente, largura, altura, cor)
	local _, p = movel(pai, "GuardaRoupa", O, pos, frente)
	local hw = largura / 2
	p("Corpo", -hw, hw, 0.25, altura, -2.1, 0, cor)
	p("Rodape", -hw + 0.1, hw - 0.1, 0, 0.25, -2, -0.1, MADEIRA_ESCURA)
	p("Cornija", -hw - 0.1, hw + 0.1, altura, altura + 0.2, -2.25, 0, cor:Lerp(Color3.new(1, 1, 1), 0.2))
	for _, lado in ipairs({ -1, 1 }) do
		local a, b = lado * 0.04, lado * (hw - 0.08)
		p("Porta", math.min(a, b), math.max(a, b), 0.35, altura - 0.12, -2.18, -2.1, cor:Lerp(Color3.new(1, 1, 1), 0.08))
		leve(p("Puxador", lado * 0.25 - 0.05, lado * 0.25 + 0.05, altura * 0.42, altura * 0.42 + 1.2, -2.3, -2.18, METAL, MAT.Metal))
	end
end

local function estante(pai, O, pos, frente, largura, altura, semente)
	local _, p, cil = movel(pai, "Estante", O, pos, frente)
	local hw, d = largura / 2, 1.5
	local rnd = Random.new(semente or 1)
	p("Lado", -hw, -hw + 0.22, 0, altura, -d, 0, MADEIRA)
	p("Lado", hw - 0.22, hw, 0, altura, -d, 0, MADEIRA)
	p("Fundo", -hw, hw, 0, altura, -0.1, 0, MADEIRA_ESCURA)
	p("Topo", -hw, hw, altura - 0.2, altura, -d, 0, MADEIRA)
	local passo = 1.65
	local y = 0
	while y + 0.2 < altura - 0.4 do
		p("Prateleira", -hw + 0.22, hw - 0.22, y, y + 0.2, -d, -0.1, MADEIRA)
		local fim = hw - 0.3
		if rnd:NextNumber() < 0.45 then
			-- um enfeite no fim da prateleira: um vasinho ou uma caixa
			fim = hw - 1.3
			if rnd:NextNumber() < 0.5 then
				leve(cil("Vasinho", hw - 0.75, y + 0.45, -0.75, 0.5, 0.5, rgb(214, 120, 90), MAT.SmoothPlastic))
				leve(p("Folhas", hw - 1.0, hw - 0.5, y + 0.7, y + 1.1, -1.0, -0.5, rgb(90, 160, 90), MAT.Grass))
			else
				leve(p("Caixa", hw - 1.15, hw - 0.35, y + 0.2, y + 0.75, -1.2, -0.3, rgb(120, 170, 200)))
			end
		end
		livros(p, rnd, -hw + 0.3, fim, y + 0.2, -d + 0.15, -0.2, passo - 0.35)
		y += passo
	end
end

-- Móvel baixo de portas (rack de TV, aparador). Devolve a altura do tampo e as funções do móvel.
local function aparador(pai, O, pos, frente, largura, altura, nome)
	local m, p, cil, ponto = movel(pai, nome or "Aparador", O, pos, frente)
	local hw, d = largura / 2, 1.8
	p("Corpo", -hw, hw, 0.4, altura - 0.15, -d, 0, MADEIRA)
	p("Tampo", -hw - 0.05, hw + 0.05, altura - 0.15, altura, -d - 0.05, 0, MADEIRA_ESCURA)
	for _, x in ipairs({ -hw + 0.3, hw - 0.3 }) do
		p("Pe", x - 0.1, x + 0.1, 0, 0.4, -d + 0.25, -d + 0.45, MADEIRA_ESCURA)
		p("Pe", x - 0.1, x + 0.1, 0, 0.4, -0.45, -0.25, MADEIRA_ESCURA)
	end
	local n = math.max(2, math.floor(largura / 2.2 + 0.5))
	local w = largura / n
	for i = 0, n - 1 do
		local x0 = -hw + i * w
		p("Porta", x0 + 0.06, x0 + w - 0.06, 0.5, altura - 0.25, -d - 0.06, -d, BRANCO_MOVEL)
		leve(p("Puxador", x0 + w / 2 - 0.3, x0 + w / 2 + 0.3, altura - 0.6, altura - 0.52, -d - 0.14, -d - 0.06, METAL, MAT.Metal))
	end
	return altura, p, cil, ponto, m
end

local function mesaDeCentro(pai, O, pos)
	local m, p, cil, ponto = movel(pai, "MesaDeCentro", O, pos, "-z")
	p("Tampo", -2.3, 2.3, 1.25, 1.45, -1.2, 1.2, MADEIRA_ESCURA)
	p("Prateleira", -2.1, 2.1, 0.35, 0.5, -1.0, 1.0, MADEIRA)
	for _, x in ipairs({ -2.05, 2.05 }) do
		for _, z in ipairs({ -0.95, 0.95 }) do
			p("Pe", x - 0.12, x + 0.12, 0, 1.25, z - 0.12, z + 0.12, MADEIRA_ESCURA)
		end
	end
	leve(p("Revista", -1.6, -0.5, 1.45, 1.52, -0.5, 0.3, rgb(230, 90, 80)))
	leve(p("Revista", -1.5, -0.6, 1.52, 1.58, -0.4, 0.35, rgb(80, 140, 210)))
	leve(cil("Caneca", 1.1, 1.75, 0.2, 0.6, 0.45, rgb(250, 250, 246), MAT.SmoothPlastic))
	leve(cil("Fruteira", 0.2, 1.55, -0.2, 0.2, 1.1, rgb(220, 214, 200), MAT.SmoothPlastic))
	for i, cor in ipairs({ rgb(230, 70, 60), rgb(250, 200, 60), rgb(240, 140, 40) }) do
		bola(m, "Fruta", O, ponto(0.2 + (i - 2) * 0.3, 1.82, -0.2 + (i % 2) * 0.15), 0.38, cor)
	end
end

local function mesinhaRedonda(pai, O, pos)
	local _, p, cil, ponto = movel(pai, "MesinhaLateral", O, pos, "-z")
	cil("Tampo", 0, 2.1, 0, 0.15, 1.6, MADEIRA_ESCURA, MAT.Wood)
	cil("Haste", 0, 1.05, 0, 2, 0.2, MADEIRA_ESCURA, MAT.Wood)
	cil("Base", 0, 0.05, 0, 0.1, 1, MADEIRA_ESCURA, MAT.Wood)
	abajur(pai, O, cil, ponto, 0, 2.17, 0)
end

local function luminariaDeChao(pai, O, pos)
	local _, _, cil, ponto = movel(pai, "LuminariaDeChao", O, pos, "-z")
	leve(cil("Base", 0, 0.08, 0, 0.16, 1.1, rgb(50, 50, 54), MAT.Metal))
	leve(cil("Haste", 0, 2.9, 0, 5.6, 0.14, rgb(50, 50, 54), MAT.Metal))
	local c = leve(cil("Cupula", 0, 5.9, 0, 1.1, 1.5, rgb(250, 238, 214), MAT.Fabric))
	c.CastShadow = false
	lampadaMovel(pai, O, ponto(0, 5.8, 0), 14)
end

local function cadeira(pai, O, pos, frente, cor)
	local _, p = movel(pai, "Cadeira", O, pos, frente)
	p("Assento", -0.9, 0.9, 2.1, 2.35, -0.9, 0.9, cor)
	p("Encosto", -0.9, 0.9, 2.35, 4.4, 0.7, 0.9, cor)
	for _, x in ipairs({ -0.75, 0.75 }) do
		for _, z in ipairs({ -0.75, 0.75 }) do
			p("Pe", x - 0.08, x + 0.08, 0, 2.1, z - 0.08, z + 0.08, METAL, MAT.Metal)
		end
	end
end

-- Escrivaninha simples de parede, com livros e abajur.
local function mesaDeEstudo(pai, O, pos, frente, largura, corTampo, semente)
	local _, p, cil, ponto = movel(pai, "MesaDeEstudo", O, pos, frente)
	local hw = largura / 2
	p("Tampo", -hw, hw, 2.8, 3, -2.2, 0, corTampo)
	p("Gaveteiro", hw - 1.4, hw - 0.1, 0, 2.8, -2.1, -0.1, BRANCO_MOVEL)
	p("Gaveta", hw - 1.3, hw - 0.2, 1.5, 2.6, -2.16, -2.1, corTampo)
	p("Gaveta", hw - 1.3, hw - 0.2, 0.2, 1.3, -2.16, -2.1, corTampo)
	p("Pe", -hw + 0.1, -hw + 0.3, 0, 2.8, -2.1, -0.1, BRANCO_MOVEL)
	livros(p, Random.new(semente or 3), -hw + 0.4, -hw + 1.6, 3, -0.9, -0.2, 1.2)
	leve(p("Caderno", -0.4, 0.6, 3, 3.06, -1.6, -0.9, rgb(250, 250, 244)))
	abajur(pai, O, cil, ponto, hw - 0.6, 3, -0.6, rgb(255, 220, 240))
end

-- Porta de verdade, aberta para dentro do cômodo (encostada de lado no vão, sem atrapalhar a passagem).
-- dobradica: canto do vão no meio da parede, no chão. aoLongo: do canto da dobradiça para o outro lado do vão.
-- abre: para dentro de qual cômodo ela gira.
local function porta(pai, O, nome, dobradica, aoLongo, abre, largura, cor)
	local m = Instance.new("Model")
	m.Name = nome
	m.Parent = pai
	local w, h, e = largura - 0.2, 7.8, 0.22
	local inicio = dobradica + abre * 0.75 + aoLongo * (e / 2 + 0.38)
	local cf = CFrame.fromMatrix(O + inicio + abre * (w / 2) + Vector3.new(0, h / 2 + 0.05, 0), abre, Vector3.yAxis)
	bloco("Folha", Vector3.new(w, h, e), cf, cor, MAT.SmoothPlastic, m)
	local relevo = cor:Lerp(Color3.new(1, 1, 1), 0.12)
	for _, lado in ipairs({ -1, 1 }) do
		for _, faixa in ipairs({ { 0.5, 3.4 }, { 4.2, 7.3 } }) do
			local ph = faixa[2] - faixa[1]
			leve(bloco("Almofada", Vector3.new(w - 1, ph, 0.06), cf * CFrame.new(0, -h / 2 + faixa[1] + ph / 2, lado * (e / 2 + 0.03)), relevo, MAT.SmoothPlastic, m))
		end
		local mac = leve(bloco("Macaneta", Vector3.new(0.34, 0.34, 0.34), cf * CFrame.new(w / 2 - 0.45, -h / 2 + 3.7, lado * (e / 2 + 0.2)), rgb(200, 176, 110), MAT.Metal, m))
		mac.Shape = Enum.PartType.Ball
		leve(bloco("Espelho", Vector3.new(0.25, 0.7, 0.04), cf * CFrame.new(w / 2 - 0.45, -h / 2 + 3.6, lado * (e / 2 + 0.02)), rgb(200, 176, 110), MAT.Metal, m))
	end
	return m
end

-- Pufe redondo (bola afundada no chão).
local function pufe(pai, O, pos, cor)
	local b = bloco("Pufe", Vector3.new(2.8, 2.8, 2.8), CFrame.new(O + pos + Vector3.new(0, 0.75, 0)), cor, MAT.Fabric, pai)
	b.Shape = Enum.PartType.Ball
	return b
end

-- Bancada de cozinha encostada na parede: armário embaixo, tampo de pedra; pia opcional (com torneira).
local function bancada(pai, O, pos, frente, largura, comPia)
	local _, p, cil = movel(pai, comPia and "Pia" or "Bancada", O, pos, frente)
	local hw, d, h = largura / 2, 2.6, 3.4
	p("Base", -hw + 0.05, hw - 0.05, 0, 0.3, -d + 0.3, 0, rgb(70, 70, 74))
	p("Corpo", -hw, hw, 0.3, h - 0.2, -d + 0.1, 0, BRANCO_MOVEL)
	p("Tampo", -hw, hw, h - 0.2, h, -d - 0.08, 0, rgb(72, 74, 80), MAT.Marble)
	local n = math.max(1, math.floor(largura / 1.9 + 0.5))
	local w = largura / n
	for i = 0, n - 1 do
		local x0 = -hw + i * w
		p("Porta", x0 + 0.05, x0 + w - 0.05, 0.4, h - 0.3, -d + 0.02, -d + 0.1, rgb(214, 228, 220))
		leve(p("Puxador", x0 + w / 2 - 0.35, x0 + w / 2 + 0.35, h - 0.7, h - 0.62, -d - 0.04, -d + 0.02, METAL, MAT.Metal))
	end
	if comPia then
		leve(p("Cuba", -1.2, 1.2, h, h + 0.04, -2.1, -0.6, rgb(170, 174, 180), MAT.Metal))
		leve(p("Ralo", -0.15, 0.15, h + 0.04, h + 0.05, -1.5, -1.2, rgb(60, 60, 64), MAT.Metal))
		leve(cil("Torneira", 0, h + 0.6, -0.35, 1.2, 0.16, METAL, MAT.Metal))
		leve(p("Bico", -0.08, 0.08, h + 1.1, h + 1.25, -0.95, -0.35, METAL, MAT.Metal))
	end
	return p, cil, h
end

-- Armário alto de cozinha (preso na parede, em cima da bancada).
local function armarioAlto(pai, O, pos, frente, largura)
	local _, p = movel(pai, "ArmarioAlto", O, pos, frente)
	local hw = largura / 2
	p("Corpo", -hw, hw, 6.6, 9.6, -1.4, 0, BRANCO_MOVEL)
	local n = math.max(1, math.floor(largura / 1.9 + 0.5))
	local w = largura / n
	for i = 0, n - 1 do
		local x0 = -hw + i * w
		p("Porta", x0 + 0.05, x0 + w - 0.05, 6.7, 9.5, -1.48, -1.4, rgb(214, 228, 220))
		leve(p("Puxador", x0 + w / 2 - 0.35, x0 + w / 2 + 0.35, 6.85, 6.93, -1.56, -1.48, METAL, MAT.Metal))
	end
end

local function geladeira(pai, O, pos, frente)
	local _, p = movel(pai, "Geladeira", O, pos, frente)
	local cor = rgb(222, 226, 230)
	p("Corpo", -1.7, 1.7, 0.1, 7.6, -2.9, 0, cor)
	p("PortaCima", -1.66, 1.66, 5.15, 7.55, -2.98, -2.9, cor:Lerp(Color3.new(1, 1, 1), 0.3))
	p("PortaBaixo", -1.66, 1.66, 0.15, 5.05, -2.98, -2.9, cor:Lerp(Color3.new(1, 1, 1), 0.3))
	leve(p("Puxador", 1.15, 1.3, 5.45, 6.9, -3.2, -2.98, METAL, MAT.Metal))
	leve(p("Puxador", 1.15, 1.3, 2.8, 4.75, -3.2, -2.98, METAL, MAT.Metal))
	-- desenho das crianças preso com ímãs
	leve(p("Desenho", -1.2, 0, 3.1, 4.4, -3.01, -2.98, rgb(255, 252, 236)))
	leve(p("Rabisco", -1.0, -0.3, 3.5, 3.6, -3.02, -3.01, rgb(230, 80, 80)))
	leve(p("Rabisco", -0.8, -0.2, 3.85, 3.95, -3.02, -3.01, rgb(70, 130, 220)))
	leve(p("Ima", -0.7, -0.5, 4.3, 4.5, -3.06, -3.0, rgb(250, 200, 60)))
	leve(p("Ima", 0.3, 0.55, 6.4, 6.65, -3.06, -2.98, rgb(120, 200, 120)))
end

-- Coifa em cima do fogão, com a chaminé até o teto.
local function coifa(pai, O, pos, frente, largura, teto)
	local _, p = movel(pai, "Coifa", O, pos, frente)
	p("Coifa", -largura / 2, largura / 2, 7, 7.6, -2.2, 0, rgb(186, 190, 196), MAT.Metal)
	p("Chamine", -0.6, 0.6, 7.6, teto, -1.2, 0, rgb(186, 190, 196), MAT.Metal)
end

-- Banco de sapatos com cabideiro de parede (no hall).
local function bancoECabides(pai, O, pos, frente)
	local _, p, cil = movel(pai, "BancoECabides", O, pos, frente)
	p("Banco", -1.8, 1.8, 1.6, 1.85, -1.4, 0, MADEIRA)
	p("Prateleira", -1.7, 1.7, 0.4, 0.55, -1.3, 0, MADEIRA)
	for _, x in ipairs({ -1.7, 1.7 }) do
		p("Lado", x - 0.1, x + 0.1, 0, 1.6, -1.4, 0, MADEIRA_ESCURA)
	end
	for i, cor in ipairs({ rgb(230, 80, 70), rgb(70, 120, 200), rgb(250, 200, 70) }) do
		local x = -1.2 + (i - 1) * 0.9
		leve(p("Tenis", x - 0.3, x + 0.3, 0.55, 0.85, -1.1, -0.2, cor))
	end
	p("Tabua", -1.8, 1.8, 5.6, 6, -0.15, 0, MADEIRA_ESCURA)
	for i, cor in ipairs({ rgb(200, 90, 70), rgb(90, 140, 190), rgb(240, 196, 80) }) do
		local x = -1.2 + (i - 1) * 1.2
		leve(cil("Gancho", x, 5.7, -0.35, 0.4, 0.14, METAL, MAT.Metal, true))
		leve(p("Casaco", x - 0.45, x + 0.45, 3.4, 5.6, -0.6, -0.2, cor, MAT.Fabric))
	end
end

-- Mancebo (cabideiro de pé) perto da porta de entrada.
local function mancebo(pai, O, pos)
	local _, p, cil = movel(pai, "Mancebo", O, pos, "-z")
	leve(cil("Base", 0, 0.08, 0, 0.16, 1.4, MADEIRA_ESCURA, MAT.Wood))
	cil("Haste", 0, 3.2, 0, 6.2, 0.24, MADEIRA_ESCURA, MAT.Wood)
	leve(p("Casaco", -0.5, 0.5, 3.6, 5.9, -0.6, -0.15, rgb(196, 120, 80), MAT.Fabric))
	leve(cil("Chapeu", 0.3, 6.3, 0.2, 0.35, 0.9, rgb(70, 90, 140), MAT.Fabric))
end

local function bauDeBrinquedos(pai, O, pos, frente)
	local m, p, _, ponto = movel(pai, "BauDeBrinquedos", O, pos, frente)
	p("Caixa", -1.5, 1.5, 0, 1.6, -1.6, 0, rgb(250, 196, 80))
	p("Tampa", -1.55, 1.55, 1.6, 1.8, -1.65, 0.05, rgb(232, 96, 80))
	leve(p("Estrela", -0.4, 0.4, 0.5, 1.2, -1.66, -1.6, rgb(70, 140, 220)))
	bola(m, "Bola", O, ponto(2.2, 0.5, -1.2), 1, rgb(80, 180, 120))
end

local function microondas(p, x, y, z)
	leve(p("Microondas", x - 1, x + 1, y, y + 1.2, z - 1.4, z, rgb(60, 62, 66), MAT.Metal))
	leve(p("Visor", x - 0.8, x + 0.3, y + 0.2, y + 1, z - 1.43, z - 1.4, rgb(30, 30, 34), MAT.Glass))
end

---------------------------------------------------------------------------
-- Bairro: casa dos Blitz, quintal e rua
---------------------------------------------------------------------------

-- Tudo o que é de peças dentro da casa: portas, cortinas, quadros, móveis de parede, luminárias e tapetes.
-- Medidas na mesma conta da casa (W = 22, D = 16): faces de dentro das paredes em x = ±21.5 e z = ±15.5,
-- paredes do meio em x = 2 e z = 0. As cortinas da sala vão até o chão; as dos quartos, até logo abaixo da janela.
local function decorarCasa(casa, O, A2)
	local d = pasta("Decoracao", casa)
	local P2 = A2 + 0.2
	local J0, J1 = JANELA[1], JANELA[2]
	local X, Z = Vector3.xAxis, Vector3.zAxis

	-- Portas de verdade, abertas para dentro (o vão continua livre para os atores passarem).
	local portas = pasta("Portas", d)
	local branca, madeira = rgb(250, 248, 242), rgb(150, 92, 62)
	porta(portas, O, "Porta_Entrada", Vector3.new(-14, 0, 16), X, -Z, 4, madeira)
	porta(portas, O, "Porta_SalaCozinha", Vector3.new(2, 0, -6), -Z, X, 4, branca)
	porta(portas, O, "Porta_CozinhaHall", Vector3.new(12, 0, 0), -X, Z, 4, branca)
	porta(portas, O, "Porta_Quintal", Vector3.new(18, 0, -16), -X, Z, 4, madeira)
	porta(portas, O, "Porta_QuartoZuko", Vector3.new(2, P2, 8), -Z, X, 4, branca)
	porta(portas, O, "Porta_QuartoVexa", Vector3.new(18, P2, 0), -X, -Z, 4, branca)

	-- Cortinas.
	local cortinas = pasta("Cortinas", d)
	local corSala, corZuko, corVexa, corCozinha = rgb(200, 126, 98), rgb(110, 164, 206), rgb(238, 168, 198), rgb(250, 236, 196)
	cortina(cortinas, O, Vector3.new(-18, 0, 16), "-z", 4, J0, J1, 0.4, corSala)
	cortina(cortinas, O, Vector3.new(-4, 0, 16), "-z", 4, J0, J1, 0.4, corSala)
	cortina(cortinas, O, Vector3.new(-22, 0, 0), "+x", 8, J0, J1, 0.4, corSala)
	cortina(cortinas, O, Vector3.new(-15, 0, -16), "+z", 6, J0, J1, 0.4, corSala)
	cortina(cortinas, O, Vector3.new(22, 0, -8), "-x", 4, J0, J1, J0 - 0.8, corCozinha)
	cortina(cortinas, O, Vector3.new(-15, A2, 16), "-z", 6, J0, J1, J0 - 0.8, corZuko)
	cortina(cortinas, O, Vector3.new(-4, A2, 16), "-z", 4, J0, J1, J0 - 0.8, corZuko)
	cortina(cortinas, O, Vector3.new(-13, A2, -16), "+z", 6, J0, J1, J0 - 0.8, corZuko)
	cortina(cortinas, O, Vector3.new(-22, A2, 0), "+x", 8, J0, J1, J0 - 0.8, corZuko)
	cortina(cortinas, O, Vector3.new(13, A2, -16), "+z", 6, J0, J1, J0 - 0.8, corVexa)
	cortina(cortinas, O, Vector3.new(22, A2, -8), "-x", 4, J0, J1, J0 - 0.8, corVexa)

	-- Sala: rack da TV, mesa de centro, mesinha com abajur, luminária de chão, estante, aparador, quadros e relógio.
	local sala = pasta("Sala", d)
	aparador(sala, O, Vector3.new(-5, 0, -15.5), "+z", 9, 2.1, "RackTV")
	mesaDeCentro(sala, O, Vector3.new(-5, 0.2, -8.8))
	mesinhaRedonda(sala, O, Vector3.new(0.65, 0, -2.6))
	luminariaDeChao(sala, O, Vector3.new(-11.6, 0, -1.4))
	estante(sala, O, Vector3.new(-21.5, 0, 10), "+x", 5, 7.5, 2)
	do
		local h, p, cil = aparador(sala, O, Vector3.new(1.5, 0, 12), "-x", 4, 2.8, "Aparador")
		for i, cor in ipairs({ rgb(240, 150, 120), rgb(120, 180, 220) }) do
			local x = -1.3 + (i - 1) * 0.9
			leve(p("PortaRetrato", x - 0.35, x + 0.35, h, h + 0.9, -1.0, -0.88, rgb(40, 40, 44)))
			leve(p("Foto", x - 0.25, x + 0.25, h + 0.1, h + 0.8, -1.02, -1.0, cor))
		end
		leve(cil("Vaso", 1, h + 0.5, -0.9, 1, 0.6, rgb(70, 120, 170), MAT.SmoothPlastic))
		leve(p("Folhas", 0.6, 1.4, h + 1, h + 1.9, -1.3, -0.5, rgb(90, 160, 90), MAT.Grass))
	end
	quadro(sala, O, Vector3.new(1.5, 6.2, 12), "-x", 4, 2.6, "paisagem")
	quadro(sala, O, Vector3.new(-21.5, 6.4, -8.8), "+x", 3.2, 2.4, "abstrato")
	relogio(sala, O, Vector3.new(-5, 9.2, -15.5), "+z")
	tapete(sala, O, Vector3.new(-12, 0, 14.3), 3, 1.6, rgb(150, 110, 80), rgb(110, 80, 60))
	mancebo(sala, O, Vector3.new(-8.6, 0, 13.6))

	-- Cozinha: bancada e pia no fundo, coifa no fogão, armário alto, bancada com micro-ondas, geladeira, relógio.
	local cozinha = pasta("Cozinha", d)
	do
		local p, cil, h = bancada(cozinha, O, Vector3.new(4.25, 0, -15.5), "+z", 3.5, false)
		leve(cil("Chaleira", 0.7, h + 0.45, -1.1, 0.9, 0.8, rgb(220, 84, 70), MAT.SmoothPlastic))
		leve(p("TabuaDeCorte", -1.3, -0.2, h, h + 0.08, -2, -0.7, MADEIRA, MAT.Wood))
		for i, cor in ipairs({ rgb(250, 240, 220), rgb(220, 190, 150), rgb(200, 90, 70) }) do
			leve(cil("Pote", -1.2 + (i - 1) * 0.55, h + 0.35, -0.35, 0.7, 0.45, cor, MAT.Glass))
		end
	end
	bancada(cozinha, O, Vector3.new(8, 0, -15.5), "+z", 4, true)
	coifa(cozinha, O, Vector3.new(11.8, 0, -15.5), "+z", 3.8, A2 - 1)
	armarioAlto(cozinha, O, Vector3.new(4.05, 0, -15.5), "+z", 3.1)
	do
		local p, _, h = bancada(cozinha, O, Vector3.new(21.5, 0, -13.5), "-x", 4, false)
		microondas(p, 0, h, -0.1)
	end
	geladeira(cozinha, O, Vector3.new(21.5, 0, -2.2), "-x")
	relogio(cozinha, O, Vector3.new(2.5, 7.5, -3), "+x")
	quadro(cozinha, O, Vector3.new(16, 6, -0.5), "-z", 3, 2.2, "flores")

	-- Hall: banco de sapatos com casacos, passadeira e foto da família.
	local hall = pasta("Hall", d)
	bancoECabides(hall, O, Vector3.new(21.5, 0, 5.5), "-x")
	tapete(hall, O, Vector3.new(11, 0, 6.5), 10, 3, rgb(120, 150, 190), rgb(70, 90, 130))
	quadro(hall, O, Vector3.new(17, 5.5, 0.5), "+z", 3, 2.2, "foto")
	quadro(hall, O, Vector3.new(21.5, A2 + 6, 4), "-x", 3, 2.2, "paisagem")
	tapete(hall, O, Vector3.new(12, P2, 5), 8, 3, rgb(214, 190, 150), rgb(160, 130, 100))

	-- Quarto do Zuko e da Pip.
	local qp = pasta("QuartoZukoPip", d)
	criadoMudo(qp, O, Vector3.new(-21.5, P2, -6.5), "+x", rgb(200, 230, 250))
	criadoMudo(qp, O, Vector3.new(-21.5, P2, 6.5), "+x", rgb(255, 220, 240))
	guardaRoupa(qp, O, Vector3.new(1.5, P2, -6), "-x", 4, 7.5, rgb(150, 192, 222))
	estante(qp, O, Vector3.new(1.5, P2, 12), "-x", 4, 6.5, 5)
	cadeira(qp, O, Vector3.new(-4, P2, -11.1), "-z", rgb(230, 90, 70))
	bauDeBrinquedos(qp, O, Vector3.new(-4, P2, 15.5), "-z")
	pufe(qp, O, Vector3.new(-12.5, P2, 11.5), rgb(230, 96, 80))
	pufe(qp, O, Vector3.new(-15, P2, 13.4), rgb(80, 140, 220))
	tapete(qp, O, Vector3.new(-9, P2, 0), 9, 7, rgb(250, 210, 110), rgb(90, 160, 120))
	quadro(qp, O, Vector3.new(-4, A2 + 7.2, -15.5), "+z", 3, 2, "abstrato")
	quadro(qp, O, Vector3.new(-19.8, A2 + 6.5, -15.5), "+z", 2.4, 2, "paisagem")

	-- Quarto da Vexa.
	local qk = pasta("QuartoVexa", d)
	criadoMudo(qk, O, Vector3.new(3.45, P2, -15.5), "+z", rgb(255, 210, 230))
	guardaRoupa(qk, O, Vector3.new(10.5, P2, -0.5), "-z", 4, 7.5, rgb(240, 204, 222))
	mesaDeEstudo(qk, O, Vector3.new(2.5, P2, -4.2), "+x", 4, rgb(250, 250, 250), 9)
	cadeira(qk, O, Vector3.new(5.2, P2, -4.2), "-x", rgb(240, 150, 190))
	estante(qk, O, Vector3.new(21.5, P2, -13.6), "-x", 3.6, 5, 11)
	pufe(qk, O, Vector3.new(20, P2, -3), rgb(180, 140, 220))
	tapete(qk, O, Vector3.new(13, P2, -7), 6, 6, rgb(250, 220, 236), rgb(200, 150, 200), true)
	quadro(qk, O, Vector3.new(2.5, A2 + 7, -4.2), "+x", 3, 2, "flores")
	quadro(qk, O, Vector3.new(21.5, A2 + 6.5, -3), "-x", 2.6, 2, "paisagem")
	return d
end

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
	caixa(casa, "Piso_QuartoZukoPip", O, -W, 2, A2, A2 + 0.2, -D, D, COR.carpete, MAT.Fabric)
	caixa(casa, "Piso_QuartoVexa", O, 2, W, A2, A2 + 0.2, -D, 0, COR.piso_madeira, MAT.WoodPlanks)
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
	-- 2º andar: quarto do Zuko e da Pip | hall (porta); quarto da Vexa | hall (porta).
	parede(paredes, "QuartoZuko_Hall", O, Vector2.new(2, -D), Vector2.new(2, D), A2, TOPO - A2, COR.quartoZuko, { vao(-D, 4, 8, PORTA) })
	parede(paredes, "QuartoVexa_Hall", O, Vector2.new(2, 0), Vector2.new(W, 0), A2, TOPO - A2, COR.quartoVexa, { vao(2, 14, 18, PORTA) })

	-- Entrada: degrau, marquise sobre a porta e arandela (acende à noite com os postes).
	caixa(casa, "Degrau_Entrada", O, -15, -9, -1, 0.4, D + 0.5, D + 3, COR.calcada, MAT.Concrete)
	caixa(casa, "Marquise", O, -16, -8, 9.4, 9.8, D + 0.5, D + 4, COR.moldura, MAT.SmoothPlastic)
	lampada(casa, "Arandela_Entrada", O, Vector3.new(-12, 8.9, D + 1.2), rgb(255, 214, 160), 1, 14, "Rua")

	-- Luzes (uma por cômodo), quentes e contidas.
	local luzes = pasta("Luzes", casa)
	luz(luzes, "Luz_Sala", O, Vector3.new(-10, A2 - 1.2, 0))
	luz(luzes, "Luz_Cozinha", O, Vector3.new(12, A2 - 1.2, -8), rgb(255, 240, 220))
	luz(luzes, "Luz_Hall", O, Vector3.new(12, A2 - 1.2, 6))
	luz(luzes, "Luz_QuartoZukoPip", O, Vector3.new(-10, TOPO - 0.4, 0))
	luz(luzes, "Luz_QuartoVexa", O, Vector3.new(12, TOPO - 0.4, -8))
	luz(luzes, "Luz_HallCima", O, Vector3.new(12, TOPO - 0.4, 4))

	-- Objetos da loja. A caixa de cada um tem a frente marcada ("-z", "+z", "-x", "+x"): o móvel olha para lá.
	-- Faces de dentro das paredes: x = -21.5 e 21.5, z = -15.5 e 15.5; parede do meio em x = 2 e z = 0 (±0.5).
	-- Caixas no tamanho de um R6 (5 studs de altura): sofá fundo o bastante, cama que cabe o corpo, mesa com cadeiras.
	local P2 = A2 + 0.2 -- piso de cima (o carpete fica por cima da laje)
	-- Sala: TV no rack da parede do fundo, sofá de frente para ela, poltrona de lado, a porta de entrada livre.
	lugar(lugares, "TV", O, Vector3.new(-5, 2.1 + 2.5, -14.7), Vector3.new(7, 5, 1.2), "TV", "+z")
	lugar(lugares, "Roteador", O, Vector3.new(-0.9, 2.1 + 0.5, -14.6), Vector3.new(1, 1, 1.5), "Roteador", "+z")
	-- Tecido: os modelos da loja vêm cinza-escuro; cor viva lê melhor no celular (sofá azul-petróleo, poltrona mostarda).
	lugar(lugares, "Sofa", O, Vector3.new(-5, 1.8, -2.6), Vector3.new(10, 3.6, 5.2), "Sofa", "-z")
		:SetAttribute("Tecido", rgb(58, 128, 152))
	lugar(lugares, "Poltrona", O, Vector3.new(-15.5, 2.15, -8.8), Vector3.new(5.3, 4.3, 3.7), "Poltrona", "+x")
		:SetAttribute("Tecido", rgb(224, 164, 58))
	lugar(lugares, "Tapete", O, Vector3.new(-5, 0.1, -8.8), Vector3.new(12, 0.2, 7.5), "Tapete", "-z")
	lugar(lugares, "Vaso_Sala", O, Vector3.new(-20, 2.3, 14), Vector3.new(2.4, 4.6, 2.2), "Vaso")
	-- Cozinha: pia e fogão na parede do fundo, mesa no meio, a geladeira (de peças) perto do hall.
	lugar(lugares, "Fogao", O, Vector3.new(11.8, 1.95, -14.1), Vector3.new(3.6, 3.9, 2.8), "Fogao", "+z")
	lugar(lugares, "Mesa_Cozinha", O, Vector3.new(11.5, 2.5, -6.6), Vector3.new(8, 5, 8), "MesaJantar", "-z")
	lugar(lugares, "Vaso_Hall", O, Vector3.new(20, 1.4, 1.8), Vector3.new(2, 2.8, 2), "Arbusto")
	-- Quarto do Zuko e da Pip: camas com a cabeceira na parede da esquerda, escrivaninha no fundo.
	lugar(lugares, "Cama_Zuko", O, Vector3.new(-17.5, P2 + 1.75, -10), Vector3.new(5, 3.5, 8), "Cama", "+x")
		:SetAttribute("Colcha", rgb(70, 130, 200))
	lugar(lugares, "Cama_Pip", O, Vector3.new(-17.5, P2 + 1.75, 10), Vector3.new(5, 3.5, 8), "Cama", "+x")
		:SetAttribute("Colcha", rgb(250, 190, 70))
	lugar(lugares, "Escrivaninha_Zuko", O, Vector3.new(-4, P2 + 1.45, -13.75), Vector3.new(9.8, 2.9, 3.5), "Escrivaninha", "+z")
	-- Quarto da Vexa: cama com a cabeceira na parede do fundo.
	lugar(lugares, "Cama_Vexa", O, Vector3.new(6.6, P2 + 1.75, -11.5), Vector3.new(5, 3.5, 8), "Cama", "+z")
		:SetAttribute("Colcha", rgb(236, 140, 186))
	lugar(lugares, "Caixa_Hall_1", O, Vector3.new(17, P2 + 1.1, 6), Vector3.new(2.2, 2.2, 2.2), "CaixaPapelao", 15)
	lugar(lugares, "Caixa_Hall_2", O, Vector3.new(19.5, P2 + 0.8, 7.5), Vector3.new(1.6, 1.6, 1.6), "CaixaPapelao", -20)

	decorarCasa(casa, O, A2)

	-- Marcas de ator.
	ator(marcas, "Sala_Sofa", O, Vector3.new(-5, 0.1, -2.9), Vector3.new(-5, 0.1, -14))
	ator(marcas, "Sala_TV", O, Vector3.new(-10.8, 0.1, -13), Vector3.new(-5, 0.1, -3))
	-- Entre a mesa de centro e a poltrona, olhando para o canto da TV (a mesma direção de quem vem correndo do sofá):
	-- espaço para cair de cara sem bater em nada.
	ator(marcas, "Sala_Tapete", O, Vector3.new(-9.8, 0.1, -8.4), Vector3.new(-13.1, 0.1, -12.15))
	-- O Snuffles vira para a câmera no corte (Ator_Sala_TV_Heroi) e é visto de baixo, pelo lado da TV: quem cai no
	-- tapete fica fora do quadro vertical.
	ator(marcas, "Sala_TV_Heroi", O, Vector3.new(-10.8, 0.1, -13), Vector3.new(-6.3, 0.1, -13))
	camera(marcas, "Sala_TV_DeBaixo", O, Vector3.new(-6.6, 0.9, -13.0), Vector3.new(-10.8, 1.9, -13), 60)
	-- Do canto da TV olhando o sofá: quem corre do sofá para o tapete vem na direção da lente e cai perto dela.
	camera(marcas, "Sala_Corrida", O, Vector3.new(-14.5, 4.0, -13.5), Vector3.new(-8, 1.0, -6), 60)
	camera(marcas, "Porta_Close", O, Vector3.new(-9.6, 4.4, 7.4), Vector3.new(-12, 4.1, 12.5), 50)
	ator(marcas, "Cozinha_Geladeira", O, Vector3.new(16.6, 0.1, -2.2), Vector3.new(21, 0.1, -2.2))
	ator(marcas, "Cozinha_Mesa", O, Vector3.new(11.5, 0.1, -1.6), Vector3.new(11.5, 0.1, -6.6))
	ator(marcas, "Hall_PeDaEscada", O, Vector3.new(4, 0.1, 13), Vector3.new(20, 0.1, 13))
	ator(marcas, "Porta_Frente", O, Vector3.new(-12, 0.1, 12.5), Vector3.new(-5, 0.1, -3))
	ator(marcas, "Quarto_Zuko", O, Vector3.new(-8, P2 + 0.1, -6), Vector3.new(-4, P2 + 0.1, -14))
	ator(marcas, "Quarto_Vexa", O, Vector3.new(12, P2 + 0.1, -6), Vector3.new(6.6, P2 + 0.1, -11.5))

	-- Marcas de câmera (enquadramento em pé; FOV conforme o plano).
	camera(marcas, "Casa_Fachada", O, Vector3.new(-6, 7, 70), Vector3.new(-6, 10, 0), 60)
	-- Do canto da TV: pega o sofá de frente (rosto de quem senta), a poltrona e, no fundo, a porta de entrada.
	camera(marcas, "Sala_Aberto", O, Vector3.new(-0.5, 8.5, -14), Vector3.new(-9, 2.5, 4), 70)
	camera(marcas, "Sala_Sofa_Close", O, Vector3.new(-5, 5.2, -10), Vector3.new(-5, 4.2, -2.9), 50)
	camera(marcas, "Cozinha_Aberto", O, Vector3.new(4, 9, -1.5), Vector3.new(16, 3, -13), 70)
	camera(marcas, "Escada_DeBaixo", O, Vector3.new(4, 2, 13), Vector3.new(20, 12, 13), 60)
	camera(marcas, "Quarto_Zuko_Aberto", O, Vector3.new(0.6, A2 + 9, 14.7), Vector3.new(-16, A2 + 2, -8), 70)

	-- Episódio BANANA (releitura de um short de referência, mesmos ângulos). O Bubba senta na cadeira sul da mesa da
	-- cozinha, que no place está girada 30° para a esquerda (a frente dela olha para o noroeste); o Snuffles fica no
	-- lugar de quem filma, ao lado da câmera do plano aberto.
	ator(marcas, "Banana_Cadeira", O, Vector3.new(11.17, 0.1, -3.5), Vector3.new(8.67, 0.1, -7.83))
	ator(marcas, "Banana_Snuffles", O, Vector3.new(3.8, 0.1, -4.6), Vector3.new(11.2, 0.1, -3.6))
	ator(marcas, "Banana_Splat", O, Vector3.new(9.3, 0.1, -4.0), Vector3.new(9.3, 0.1, -8))
	ator(marcas, "Banana_EmPe", O, Vector3.new(9.98, 0.1, -2.4), Vector3.new(9.98, 0.1, 5))
	ator(marcas, "Banana_Saida", O, Vector3.new(9.98, 0.1, 3.5), Vector3.new(9.98, 0.1, 8))
	-- para onde a cadeira vai quando ele levanta com raiva (para trás e para a direita dela; ela precisa do atributo
	-- BloxAdereco = "Cadeira_Banana", ver studio/Banana.luau)
	ator(marcas, "Banana_CadeiraEmpurrada", O, Vector3.new(13.5, 0.1, -2.6), Vector3.new(13.5, 0.1, -8))
	-- celular na altura do peito, lente aberta (a cozinha é estreita); de baixo para o 2º aberto; selfie do Snuffles;
	-- câmera caída no chão no fim. Entre a mesa e a parede sobram 3,5 studs e o R6 de braços abertos tem 4: ninguém
	-- anda ali. No plano do chão o Bubba já aparece em pé e sai pelo vão da porta do hall (x 8,03 a 11,93, a
	-- largura exata dele de braços abertos: anda bem no meio, em x 9,98).
	camera(marcas, "Banana_Aberto", O, Vector3.new(2.7, 3.9, -3.0), Vector3.new(11.2, 2.4, -4.6), 72)
	camera(marcas, "Banana_Baixo", O, Vector3.new(3.2, 2.8, -2.4), Vector3.new(11.0, 2.2, -4.2), 70)
	camera(marcas, "Banana_Snuffles", O, Vector3.new(4.94, 2.35, -4.14), Vector3.new(3.65, 3.10, -4.67), 70)
	camera(marcas, "Banana_Chao", O, Vector3.new(5.5, 0.5, -6.1), Vector3.new(10, 1.9, -1.9), 75)
	return casa
end

-- Árvore de desenho feita de peças: tronco e 3 copas redondas. "e" é a escala (1 = 10 studs de altura).
local function arvoreDePecas(pai, O, pos, e, cor, sombra)
	local m = Instance.new("Model")
	m.Name = "Arvore"
	local tronco = cilindro(m, "Tronco", O, pos + Vector3.new(0, 3 * e, 0), 6 * e, 1.3 * e, rgb(112, 82, 58), MAT.Wood)
	semToque(tronco)
	local copas = {
		{ Vector3.new(0, 7.4, 0), 6.6 },
		{ Vector3.new(1.9, 6.2, 1.1), 4.8 },
		{ Vector3.new(-1.7, 6.5, -0.9), 5.2 },
	}
	for i, c in ipairs(copas) do
		local tom = i == 1 and cor or cor:Lerp(rgb(60, 110, 50), 0.25)
		bola(m, "Copa", O, pos + c[1] * e, c[2] * e, tom)
	end
	for _, p in ipairs(m:GetChildren()) do
		p.CastShadow = sombra
	end
	m.Parent = pai
	return m
end

-- Fundo do bairro: chão até o horizonte, morros em volta e árvores em fileiras. Substitui os prédios cinza, que
-- apareciam pelas janelas da casa como caixas sem detalhe. Tudo de peças, sem loja; semente fixa (sai sempre igual).
local function construirHorizonte(pai, O)
	local fundo = pasta("Horizonte", pai)
	local sorte = Random.new(11)
	-- Chão grande, um pouco abaixo da grama do bairro (não pisca), até onde a névoa esconde a borda.
	local chao = caixa(fundo, "Chao_Horizonte", O, -900, 900, -3, -0.25, -900, 900, rgb(104, 152, 78), MAT.Grass)
	chao.CastShadow = false
	-- Morros: cúpulas grandes meio enterradas, em dois anéis; os de trás ficam azulados pela atmosfera.
	local verdes = { rgb(96, 150, 74), rgb(118, 166, 82), rgb(84, 136, 70), rgb(132, 172, 90) }
	for anel, raio in ipairs({ 420, 620 }) do
		local quantos = anel == 1 and 16 or 20
		for i = 1, quantos do
			local ang = (i + sorte:NextNumber(-0.3, 0.3)) / quantos * math.pi * 2
			local d = sorte:NextNumber(220, 360) * (anel == 1 and 1 or 1.5)
			local r = raio + sorte:NextNumber(-40, 40)
			local centro = Vector3.new(math.cos(ang) * r, -d * sorte:NextNumber(0.34, 0.42), math.sin(ang) * r)
			local morro = bloco("Morro", Vector3.new(d, d, d), CFrame.new(O + centro), verdes[sorte:NextInteger(1, #verdes)], MAT.Grass, fundo)
			morro.Shape = Enum.PartType.Ball
			morro.CastShadow = false
			semToque(morro)
		end
	end
	-- Árvores: fileira atrás das casas da frente, atrás do quintal e dos lados, e um anel solto mais longe.
	local arvores = pasta("Arvores", fundo)
	local copa = { rgb(92, 158, 70), rgb(110, 170, 74), rgb(78, 140, 66), rgb(126, 178, 84) }
	local function fileira(x0, x1, z0, z1, passo, e0, e1, sombra)
		local n = math.floor(math.max(math.abs(x1 - x0), math.abs(z1 - z0)) / passo)
		for i = 0, n do
			local t = n == 0 and 0 or i / n
			local pos = Vector3.new(x0 + (x1 - x0) * t + sorte:NextNumber(-4, 4), 0, z0 + (z1 - z0) * t + sorte:NextNumber(-5, 5))
			arvoreDePecas(arvores, O, pos, sorte:NextNumber(e0, e1), copa[sorte:NextInteger(1, #copa)], sombra)
		end
	end
	fileira(-150, 150, 128, 128, 14, 1.6, 2.4, false) -- atrás das casas do outro lado da rua
	fileira(-150, 150, -110, -110, 13, 1.6, 2.6, false) -- atrás do quintal
	-- Dos lados, sem atravessar a rua (z de 30 a 58).
	fileira(-120, -120, -100, 18, 15, 1.6, 2.4, false)
	fileira(-120, -120, 72, 110, 15, 1.6, 2.4, false)
	fileira(120, 120, -100, 18, 15, 1.6, 2.4, false)
	fileira(120, 120, 72, 110, 15, 1.6, 2.4, false)
	for i = 1, 40 do
		local ang = i / 40 * math.pi * 2 + sorte:NextNumber(-0.05, 0.05)
		local r = sorte:NextNumber(190, 290)
		local pos = Vector3.new(math.cos(ang) * r, 0, math.sin(ang) * r)
		local escala = sorte:NextNumber(2, 3.2)
		local cor = copa[sorte:NextInteger(1, #copa)]
		if pos.Z < 22 or pos.Z > 66 then
			arvoreDePecas(arvores, O, pos, escala, cor, false)
		end
	end
	return fundo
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
	caixa(externo, "Calcada", O, -400, 400, -1, CALCADA, 30, 35.6, COR.calcada, MAT.Concrete)
	caixa(externo, "Guia", O, -400, 400, -1, CALCADA + 0.05, 35.6, 36, COR.guia, MAT.Concrete)
	caixa(externo, "Asfalto", O, -400, 400, -1, 0, 36, 52, COR.asfalto, MAT.Asphalt)
	caixa(externo, "Guia_Oposta", O, -400, 400, -1, CALCADA + 0.05, 52, 52.4, COR.guia, MAT.Concrete)
	caixa(externo, "Calcada_Oposta", O, -400, 400, -1, CALCADA, 52.4, 58, COR.calcada, MAT.Concrete)
	local faixas = pasta("Faixas", externo)
	for x = -396, 392, 8 do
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
	lugar(lugares, "Casinha_Snuffles", O, Vector3.new(26, 2.5, -24), Vector3.new(5, 5, 5), "CasinhaCachorro")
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

	-- Casas do outro lado da rua e atrás do quintal: é o que se vê pelas janelas da casa (antes eram prédios cinza
	-- ao longe e grama lisa até o horizonte).
	for i, x in ipairs({ -75, -5, 65 }) do
		lugar(lugares, "Casa_Vizinha_Frente_" .. i, O, Vector3.new(x, 12, 92), Vector3.new(30, 24, 30), "CasaVizinha", "-z")
	end
	for i, x in ipairs({ -45, 45 }) do
		lugar(lugares, "Casa_Vizinha_Fundo_" .. i, O, Vector3.new(x, 12, -88), Vector3.new(30, 24, 30), "CasaVizinha", "+z")
	end
	construirHorizonte(externo, O)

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
	ator(marcas, "Carteira_Zuko", O, Vector3.new(-12, 0.1, -10), Vector3.new(-30, 0.1, -10))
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
	-- O atributo Giro do modelo (±90) troca a largura com o fundo.
	if math.abs((giro % 180) - 90) < 1 then
		tX, tZ = tZ, tX
	end
	-- Lugar sem frente marcada: se o lado comprido do modelo não estiver no mesmo eixo que o da caixa, vira 90°.
	-- Lugar com frente: nunca vira sozinho (era isso que deixava a TV de costas e o sofá atravessado).
	local livre = caixaLugar:GetAttribute("Frente") == nil
	if livre and math.abs(b.X - b.Z) > 0.1 and math.abs(tX - tZ) > 0.1 and (b.X > b.Z) ~= (tX > tZ) then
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
					-- Colcha: a cama da loja vem com o pano escuro; cada quarto pinta a sua (atributo Colcha do lugar).
					local colcha = caixaLugar:GetAttribute("Colcha")
					if typeof(colcha) == "Color3" then
						for _, peca in ipairs(m:GetDescendants()) do
							if peca:IsA("BasePart") and peca.Name == "Cloth" then
								for _, aparencia in ipairs(peca:GetChildren()) do
									if aparencia:IsA("SurfaceAppearance") then
										aparencia:Destroy()
									end
								end
								peca.Color = colcha
								peca.Material = MAT.Fabric
							end
						end
					end
					-- Tecido: pinta o estofado inteiro (tudo que não é madeira, metal, almofada, manta ou cesto).
					local tecido = caixaLugar:GetAttribute("Tecido")
					if typeof(tecido) == "Color3" then
						for _, peca in ipairs(m:GetDescendants()) do
							local nomeMin = peca.Name:lower()
							if
								peca:IsA("BasePart")
								and peca.Transparency < 1
								and peca.Material ~= MAT.Wood
								and peca.Material ~= MAT.Metal
								and not nomeMin:find("pillow")
								and not nomeMin:find("blanket")
								and not nomeMin:find("basket")
							then
								for _, aparencia in ipairs(peca:GetChildren()) do
									if aparencia:IsA("SurfaceAppearance") then
										aparencia:Destroy()
									end
								end
								if peca:IsA("UnionOperation") then
									peca.UsePartColor = true
								end
								peca.Color = tecido
								peca.Material = MAT.Fabric
							end
						end
					end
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
	-- 14/12/2026: o dono achou a luz chapada e o teto escuro. Sol de fim de tarde entrando pela frente e pelo lado
	-- (latitude 55, 15h12), ambiente mais claro e neutro, cor um pouco mais viva e mais contraste.
	dia_quente = {
		ClockTime = 15.2,
		Latitude = 55,
		Brightness = 2.6,
		Exposicao = -0.05,
		Ambient = rgb(128, 124, 124),
		OutdoorAmbient = rgb(142, 142, 148),
		CorTopo = rgb(255, 236, 210),
		Tint = rgb(255, 252, 250),
		Saturation = 0.18,
		Contrast = 0.1,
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
	Lighting.GeographicLatitude = c.Latitude or 28
	Lighting.Brightness = c.Brightness
	Lighting.Ambient = c.Ambient
	Lighting.OutdoorAmbient = c.OutdoorAmbient
	Lighting.ColorShift_Top = c.CorTopo
	Lighting.ColorShift_Bottom = rgb(0, 0, 0)
	Lighting.GlobalShadows = true
	-- Luz do céu que entra pela janela e rebate: tira o ar de "caixa escura" dos cômodos.
	Lighting.EnvironmentDiffuseScale = 1
	Lighting.EnvironmentSpecularScale = 0.6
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
