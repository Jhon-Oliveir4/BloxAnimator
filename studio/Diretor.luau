--!nonstrict
-- Diretor de cena do BloxAnimator: executa um episódio compilado pelo relógio (docs/08, seções 4 e 9).
--
-- Onde fica no place:
--   ServerStorage.BloxAnimator.Diretor   (este ModuleScript)
--   ServerStorage.BloxAnimator.Claquete  (studio/Claquete.luau)
--   ServerStorage.BloxAnimator_Episodios.<EP>  (o <EP>.luau que o compilar_episodio.py gera)
--   ServerStorage.BloxAnimator_Rostos.<Personagem>.<CODIGO>  (Decal de cada rosto do kit, docs/02 seção 3)
--   ServerStorage.BloxAnimator_Animacoes.<Nome>  (KeyframeSequence feita no Editor de Animação ou vinda do Blender)
--   workspace.BloxAnimator_Elenco.<Personagem>  (Model R6 com Humanoid)
--   ServerScriptService.RodarEpisodio  (studio/RodarEpisodio.server.luau)
--
-- Como garante a sincronia (as travas do guia 08):
--   1. Cada evento é disparado pelo os.clock(), não pela contagem de quadros. Movimentos contínuos (câmera, poses,
--      caminhada, tremor) são calculados a partir do tempo, então um quadro perdido não atrasa o resto.
--   2. Claquete branca no começo; o tempo zero do episódio é 1 s (pré-rolo) depois dela. Claquete de novo no fim.
--   4. Cada evento escreve na Saída: BLOX|<EP>|<número>|<tipo>|<tempo real>. O produzir.py lê isso e a montagem põe o
--      som no tempo real de cada evento.
--
-- As animações são poses por dados (animacoes/biblioteca.json): o diretor escreve direto nas juntas (Motor6D.Transform),
-- sem publicar animação no Roblox. Ações "ks:<Nome>" tocam uma KeyframeSequence do place, e uma KeyframeSequence
-- chamada "<Personagem>_<ação>" (ou "<ação>") substitui a ação da biblioteca com o mesmo nome (animacoes/blender).
--
-- NINGUÉM RODOU ISTO NO STUDIO AINDA (feito no computador que não abre o Roblox). Rodar primeiro o EP000.

local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")

local Claquete = require(script.Parent:WaitForChild("Claquete"))

local Diretor = {}

local FPS = 60
local ALTURA_R6 = 3 -- studs do chão até o centro do HumanoidRootPart num R6
local TRANSICAO = 6 / FPS -- mistura entre uma ação e a próxima

-- Junta R6: peça-mãe, nome do Motor6D e o sinal de cada eixo, para que x>0 seja sempre "para a frente",
-- y>0 "gira para fora" e z>0 "abre para o lado" (animacoes/biblioteca.json).
local JUNTAS = {
	tronco = { "HumanoidRootPart", "RootJoint", Vector3.new(-1, 1, 1) },
	cabeca = { "Torso", "Neck", Vector3.new(-1, 1, 1) },
	bracoD = { "Torso", "Right Shoulder", Vector3.new(1, -1, 1) },
	bracoE = { "Torso", "Left Shoulder", Vector3.new(1, 1, -1) },
	pernaD = { "Torso", "Right Hip", Vector3.new(1, -1, 1) },
	pernaE = { "Torso", "Left Hip", Vector3.new(1, 1, -1) },
}
local NOMES_JUNTAS = { "tronco", "cabeca", "bracoD", "bracoE", "pernaD", "pernaE", "raiz" }

-- Tremores (docs/05): posição em studs, giro em graus, frequência em Hz.
local TREMORES = {
	pancada = { pos = 0.35, giro = 2.5, freq = 18 },
	explosao = { pos = 0.8, giro = 5, freq = 14 },
	terremoto = { pos = 0.4, giro = 1.5, freq = 9 },
	mao = { pos = 0.05, giro = 0.5, freq = 1.2 },
}

---------------------------------------------------------------------------------------------------------------
-- Curvas
---------------------------------------------------------------------------------------------------------------
local C1 = 1.70158
local CURVAS = {
	linear = function(a) return a end,
	suave = function(a) return a < 0.5 and 4 * a * a * a or 1 - ((-2 * a + 2) ^ 3) / 2 end,
	entra = function(a) return a * a * a end,
	sai = function(a) return 1 - (1 - a) ^ 3 end,
	volta = function(a) return 1 + (C1 + 1) * (a - 1) ^ 3 + C1 * (a - 1) ^ 2 end,
	elastico = function(a)
		if a <= 0 then return 0 end
		if a >= 1 then return 1 end
		return 2 ^ (-10 * a) * math.sin((a * 10 - 0.75) * (2 * math.pi / 3)) + 1
	end,
	seco = function(a) return a >= 1 and 1 or 0 end,
}

local function curva(nome, a)
	return (CURVAS[nome or "suave"] or CURVAS.suave)(math.clamp(a, 0, 1))
end

---------------------------------------------------------------------------------------------------------------
-- Poses
---------------------------------------------------------------------------------------------------------------
local ZERO = { 0, 0, 0 }

local function valor(pose, junta)
	return (pose and pose[junta]) or ZERO
end

-- Mistura duas poses (tabelas junta -> {x,y,z}); a pode passar de 1 (curvas "volta" e "elastico").
local function misturar(p1, p2, a)
	local r = {}
	for _, j in NOMES_JUNTAS do
		local v1, v2 = valor(p1, j), valor(p2, j)
		r[j] = { v1[1] + (v2[1] - v1[1]) * a, v1[2] + (v2[2] - v1[2]) * a, v1[3] + (v2[3] - v1[3]) * a }
	end
	return r
end

-- Pose de uma ação num instante (segundos desde o início dela).
local function poseDaAcao(ep, nomeAcao, decorrido, ciclo)
	local acao = ep.acoes[nomeAcao]
	if not acao then
		return ep.poses.parado
	end
	local chaves = acao.chaves
	local f
	if acao.ciclo then
		f = (decorrido / ciclo) % 1
	else
		f = decorrido * FPS
	end
	if #chaves == 1 or f <= chaves[1].q then
		return ep.poses[chaves[1].pose]
	end
	for i = 1, #chaves - 1 do
		local a, b = chaves[i], chaves[i + 1]
		if f < b.q then
			local alfa = (f - a.q) / math.max(b.q - a.q, 1e-6)
			return misturar(ep.poses[a.pose], ep.poses[b.pose], curva(b.curva, alfa))
		end
	end
	return ep.poses[chaves[#chaves].pose]
end

---------------------------------------------------------------------------------------------------------------
-- Elenco
---------------------------------------------------------------------------------------------------------------
local function prepararAtor(modelo)
	local raiz = modelo:FindFirstChild("HumanoidRootPart")
	assert(raiz, modelo.Name .. ": sem HumanoidRootPart")
	local hum = modelo:FindFirstChildOfClass("Humanoid")
	local animate = modelo:FindFirstChild("Animate")
	if animate then
		animate:Destroy() -- a animação padrão do Roblox não pode brigar com a do diretor (docs/04, seção 6)
	end
	local animador = hum and (hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum))
	if animador then
		for _, faixa in animador:GetPlayingAnimationTracks() do
			faixa:Stop(0)
		end
	end
	raiz.Anchored = true
	local juntas = {}
	for nome, def in JUNTAS do
		local pai = modelo:FindFirstChild(def[1])
		local motor = pai and pai:FindFirstChild(def[2])
		if motor and motor:IsA("Motor6D") then
			local giroC0 = motor.C0 - motor.C0.Position
			juntas[nome] = { motor = motor, giro = giroC0, inverso = giroC0:Inverse(), sinal = def[3] }
		else
			warn(("BloxAnimator: %s não tem a junta R6 %s"):format(modelo.Name, def[2]))
		end
	end
	local cabeca = modelo:FindFirstChild("Head")
	return {
		modelo = modelo,
		raiz = raiz,
		escala = modelo:GetScale(),
		animador = animador,
		juntas = juntas,
		rosto = cabeca and (cabeca:FindFirstChild("face") or cabeca:FindFirstChildOfClass("Decal")),
		acao = "parado",
		inicio = 0,
		de = nil,
		deInicio = -1,
		ultimaPose = nil,
		andar = nil,
		bipes = {},
		faixa = nil,
		fase = math.random() * 3,
	}
end

local function aplicarPose(ator, pose)
	for nome, j in ator.juntas do
		local v = valor(pose, nome)
		local s = j.sinal
		local giro = CFrame.Angles(math.rad(v[1] * s.X), math.rad(v[2] * s.Y), math.rad(v[3] * s.Z))
		local m = giro
		if nome == "tronco" then
			local r = valor(pose, "raiz")
			m = CFrame.new(r[1], r[2], -r[3]) * giro
		end
		j.motor.Transform = j.inverso * m * j.giro
	end
end

---------------------------------------------------------------------------------------------------------------
-- Animações do Blender (KeyframeSequence)
---------------------------------------------------------------------------------------------------------------
local idsRegistrados = {}
local faixasProntas = {} -- [animador][ks] = faixa já carregada no Preparar (a 1ª vez de cada ação não trava)

local function idDe(ks)
	local id = idsRegistrados[ks]
	if not id then
		id = KeyframeSequenceProvider:RegisterKeyframeSequence(ks)
		idsRegistrados[ks] = id
	end
	return id
end

local function carregarFaixa(animador, ks)
	local prontas = faixasProntas[animador]
	local faixa = prontas and prontas[ks]
	if faixa then
		prontas[ks] = nil
		return faixa
	end
	local anim = Instance.new("Animation")
	anim.AnimationId = idDe(ks)
	return animador:LoadAnimation(anim)
end

local function duracaoDe(ks)
	local fim = 0
	for _, k in ks:GetKeyframes() do
		fim = math.max(fim, k.Time)
	end
	return fim
end

local function pararSequencia(ator)
	if ator.faixa then
		ator.faixa:Stop(0.1)
		ator.faixa = nil
	end
end

-- Toca uma KeyframeSequence. Sem laço, a última pose fica segurada até a próxima ação (o corpo não volta sozinho
-- para a pose de pé: quem caiu continua no chão). Com laço e "ciclo" (segundos de dois passos), a velocidade
-- acompanha os passos do personagem.
local function tocarSequencia(ator, ks, inicio, laco, ciclo)
	local anterior = ator.faixa
	local faixa = carregarFaixa(ator.animador, ks)
	faixa.Looped = laco
	faixa.Priority = Enum.AnimationPriority.Action
	local dur = duracaoDe(ks)
	faixa:Play(0.08)
	if laco and ciclo and dur > 0 then
		faixa:AdjustSpeed(dur / ciclo)
	end
	if anterior then
		anterior:Stop(0.08) -- mistura curta entre a pose segurada e o começo da nova
	end
	ator.faixa, ator.faixaInicio, ator.faixaLaco, ator.faixaDur, ator.faixaPresa = faixa, inicio, laco, dur, false
end

-- Segura o último quadro de uma sequência sem laço (chamado a cada quadro).
local function segurarFim(ator, agora)
	local faixa = ator.faixa
	if not faixa or ator.faixaLaco or ator.faixaPresa then
		return
	end
	if agora - ator.faixaInicio >= ator.faixaDur - 2 / FPS then
		faixa:AdjustSpeed(0)
		faixa.TimePosition = math.max(ator.faixaDur - 0.001, 0)
		ator.faixaPresa = true
	end
end

-- "escala" é a do Model (Model:GetScale()): o Snuffles é um R6 em 60%, e o centro dele fica mais baixo.
local function posNaMarca(marca, escala)
	local chao = marca.Position - Vector3.new(0, marca.Size.Y / 2, 0)
	return chao + Vector3.new(0, ALTURA_R6 * (escala or 1), 0)
end

---------------------------------------------------------------------------------------------------------------
-- Procura de coisas no place
---------------------------------------------------------------------------------------------------------------
local function acharMarca(nome)
	for _, d in workspace:GetDescendants() do
		if d.Name == nome and d:IsA("BasePart") then
			return d
		end
	end
	return nil
end

local function acharRosto(quem, codigo)
	local pasta = ServerStorage:FindFirstChild("BloxAnimator_Rostos")
	local dele = pasta and pasta:FindFirstChild(quem)
	-- animacoes/elenco.json escreve EPICO; no Studio o Decal se chama ÉPICO
	return dele and (dele:FindFirstChild(codigo) or (codigo == "EPICO" and dele:FindFirstChild("ÉPICO")) or nil)
end

local acharSequencia

-- Animação feita no Blender que substitui a ação da biblioteca: "<Personagem>_<ação>" vale só para ele,
-- "<ação>" vale para todos. Sem nenhuma das duas, a ação sai das poses por dados.
local function sequenciaDaAcao(quem, nomeAcao)
	return acharSequencia(quem .. "_" .. nomeAcao) or acharSequencia(nomeAcao)
end

function acharSequencia(nome)
	local pasta = ServerStorage:FindFirstChild("BloxAnimator_Animacoes")
	local ks = pasta and pasta:FindFirstChild(nome)
	if ks and ks:IsA("KeyframeSequence") then
		return ks
	end
	local salvas = ServerStorage:FindFirstChild("RBX_ANIMSAVES") -- onde o Editor de Animação guarda
	if salvas then
		for _, d in salvas:GetDescendants() do
			if d.Name == nome and d:IsA("KeyframeSequence") then
				return d
			end
		end
	end
	return nil
end

-- Confere, antes de gravar, se tudo que o episódio usa existe no place. Devolve a lista de faltas.
function Diretor.Conferir(ep)
	local faltas = {}
	local elenco = workspace:FindFirstChild("BloxAnimator_Elenco")
	local vistos = {}
	for _, e in ep.eventos do
		-- o adereço empurrado (a cadeira) só entra no elenco no Play
		if e.quem and not vistos[e.quem] and e.tipo ~= "empurrar" then
			vistos[e.quem] = true
			if not (elenco and elenco:FindFirstChild(e.quem)) then
				table.insert(faltas, "personagem " .. e.quem .. " (workspace.BloxAnimator_Elenco)")
			end
		end
		if (e.tipo == "camera" or e.tipo == "posicionar") and not acharMarca(e.marca) then
			table.insert(faltas, "marca " .. e.marca)
		end
		if (e.tipo == "andar" or e.tipo == "objeto" or e.tipo == "empurrar") and not acharMarca(e.para) then
			table.insert(faltas, "marca " .. e.para)
		end
		if e.tipo == "rosto" and not acharRosto(e.quem, e.rosto) then
			table.insert(faltas, ("rosto %s de %s (ServerStorage.BloxAnimator_Rostos)"):format(e.rosto, e.quem))
		end
		if e.tipo == "anim" and string.sub(e.anim, 1, 3) == "ks:" and not acharSequencia(string.sub(e.anim, 4)) then
			table.insert(faltas, "animação " .. e.anim)
		end
	end
	for _, f in faltas do
		warn("BloxAnimator: falta " .. f)
	end
	if #faltas == 0 then
		print(("BloxAnimator: %s conferido, tudo no lugar."):format(ep.episodio))
	end
	return faltas
end

---------------------------------------------------------------------------------------------------------------
-- Execução
---------------------------------------------------------------------------------------------------------------
-- Antes de qualquer espera: câmera no 1º plano e atores nas marcas, para nenhum quadro da gravação mostrar o place
-- vazio (o fundo verde do Play antes do episódio começar). Rodar() chama de novo, sem problema.
function Diretor.Preparar(ep)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	camera.CameraType = Enum.CameraType.Scriptable
	local elenco = workspace:FindFirstChild("BloxAnimator_Elenco")
	-- nenhum nome flutuando sobre os personagens (as referências não mostram)
	if elenco then
		for _, d in elenco:GetDescendants() do
			if d:IsA("Humanoid") then
				d.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
				d.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
			end
		end
	end
	-- Adereços do episódio (a banana na mão): montados a cada Play, o place salvo fica sem eles.
	for _, a in ep.aderecos or {} do
		local mod = script.Parent:FindFirstChild((a.tipo == "banana" or a.tipo == "cadeira") and "Banana" or "")
		if mod and elenco and a.tipo == "cadeira" then
			require(mod).TrazerCadeira(elenco)
		elseif mod and elenco and elenco:FindFirstChild(a.quem) then
			require(mod).Montar(a.quem, a.mao or "Right Arm")
		else
			warn("BloxAnimator: adereço não montado: " .. tostring(a.tipo) .. " de " .. tostring(a.quem))
		end
	end
	for _, e in ep.eventos do
		if e.t > 0 then
			break
		end
		if e.tipo == "clima" then
			local mod = ServerStorage:FindFirstChild("ConstruirMapa")
			local ok, erro = pcall(function()
				require(mod).Clima(e.nome)
			end)
			if not ok then
				warn("BloxAnimator: clima " .. tostring(e.nome) .. ": " .. tostring(erro))
			end
		end
		local m = (e.tipo == "camera" or e.tipo == "posicionar") and acharMarca(e.marca)
		if m and e.tipo == "camera" then
			local fov = e.fov or m:GetAttribute("FOV") or 70
			camera.CFrame = m.CFrame
			camera.FieldOfView = fov
			workspace:SetAttribute("BloxCameraCF", m.CFrame)
			workspace:SetAttribute("BloxCameraFOV", fov)
		elseif m and e.tipo == "posicionar" then
			local modelo = elenco and elenco:FindFirstChild(e.quem)
			local raiz = modelo and modelo:FindFirstChild("HumanoidRootPart")
			if raiz then
				local pos = posNaMarca(m, modelo:GetScale())
				raiz.CFrame = CFrame.lookAt(pos, pos + m.CFrame.LookVector)
			end
		end
	end
	-- Carrega já as animações do Blender que o episódio usa: registrar e carregar na hora da ação dava trancos
	-- no 1º segundo da tomada (o conferir_gravacao achou 4 em 0,1 a 0,3 s na 1ª gravação em Run).
	for _, e in ep.eventos do
		local ks
		if e.tipo == "anim" and e.anim then
			ks = string.sub(e.anim, 1, 3) == "ks:" and acharSequencia(string.sub(e.anim, 4)) or sequenciaDaAcao(e.quem, e.anim)
		elseif e.tipo == "andar" and e.modo then
			ks = sequenciaDaAcao(e.quem, e.modo)
		end
		local modelo = ks and elenco and elenco:FindFirstChild(e.quem)
		local hum = modelo and modelo:FindFirstChildOfClass("Humanoid")
		local animador = hum and (hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum))
		if animador then
			faixasProntas[animador] = faixasProntas[animador] or {}
			if not faixasProntas[animador][ks] then
				local anim = Instance.new("Animation")
				anim.AnimationId = idDe(ks)
				local faixa = animador:LoadAnimation(anim)
				faixa:Play(0, 0.0001)
				faixa:Stop(0)
				faixasProntas[animador][ks] = faixa
			end
		end
	end
end

function Diretor.Rodar(ep)
	local camera = workspace.CurrentCamera
	assert(camera, "Diretor: sem câmera")
	local okMapa, Mapa = pcall(function()
		return require(ServerStorage:FindFirstChild("ConstruirMapa"))
	end)

	local elencoPasta = workspace:FindFirstChild("BloxAnimator_Elenco")
	local atores = {}
	local function ator(quem)
		if atores[quem] == nil then
			local m = elencoPasta and elencoPasta:FindFirstChild(quem)
			atores[quem] = m and prepararAtor(m) or false
			if not m then
				warn("BloxAnimator: personagem ausente: " .. quem)
			end
		end
		return atores[quem] or nil
	end

	local camEstado = nil
	local tremores = {}
	local voos = {}
	local empurroes = {}
	local marcas = {}
	local function marca(nome)
		if marcas[nome] == nil then
			marcas[nome] = acharMarca(nome) or false
			if not marcas[nome] then
				warn("BloxAnimator: marca ausente: " .. nome)
			end
		end
		return marcas[nome] or nil
	end

	local function registrar(e, agora)
		print(("BLOX|%s|%d|%s|%.4f"):format(ep.episodio, e.id, e.tipo, agora))
	end

	-- Executa um evento no instante "agora" (segundos do episódio).
	local function executar(e, agora)
		local t = e.tipo
		if t == "camera" then
			local m = marca(e.marca)
			if m then
				camEstado = {
					base = m.CFrame, fov = e.fov or m:GetAttribute("FOV") or 70, inicio = e.t, dur = e.dur,
					mover = e.mover, quanto = e.quanto or 0, inclinar = e.inclinar or 0,
				}
			end
		elseif t == "clima" then
			if okMapa and Mapa and Mapa.Clima then
				local ok, erro = pcall(Mapa.Clima, e.nome)
				if not ok then warn("BloxAnimator: clima " .. e.nome .. ": " .. tostring(erro)) end
			end
		elseif t == "posicionar" then
			local a, m = ator(e.quem), marca(e.marca)
			if a and m then
				local pos = posNaMarca(m, a.escala)
				a.raiz.CFrame = CFrame.lookAt(pos, pos + m.CFrame.LookVector)
			end
		elseif t == "anim" then
			local a = ator(e.quem)
			if a then
				local ks
				if string.sub(e.anim, 1, 3) == "ks:" then
					ks = acharSequencia(string.sub(e.anim, 4))
				else
					ks = sequenciaDaAcao(e.quem, e.anim)
				end
				if ks and a.animador then
					tocarSequencia(a, ks, e.t, false)
				else
					pararSequencia(a)
					a.de, a.deInicio = a.ultimaPose, e.t
					a.acao, a.inicio = e.anim, e.t
				end
			end
		elseif t == "andar" then
			local a, m = ator(e.quem), marca(e.para)
			if a and m then
				local de = a.raiz.Position
				local para = posNaMarca(m, a.escala)
				a.andar = { de = de, para = para, inicio = e.t, dur = e.dur, ciclo = e.ciclo, modo = e.modo }
				local ks = a.animador and sequenciaDaAcao(e.quem, e.modo)
				if ks then
					-- ciclo do Blender em laço, na velocidade dos passos do personagem
					tocarSequencia(a, ks, e.t, true, e.ciclo)
				else
					pararSequencia(a)
					a.de, a.deInicio = a.ultimaPose, e.t
					a.acao, a.inicio = e.modo, e.t
				end
			end
		elseif t == "rosto" then
			local a = ator(e.quem)
			local decal = acharRosto(e.quem, e.rosto)
			if a and a.rosto and decal then
				a.rosto.Texture = decal.Texture
			end
		elseif t == "fala" then
			local a = ator(e.quem)
			if a then a.bipes = e.bipes end
		elseif t == "tremor" then
			table.insert(tremores, { def = TREMORES[e.nome] or TREMORES.pancada, inicio = e.t, dur = e.dur, semente = math.random() * 100 })
		elseif t == "flash" then
			task.spawn(Claquete.Bater, camera, 3)
		elseif t == "objeto" then
			local a, m = ator(e.quem), marca(e.para)
			local obj = a and a.modelo:FindFirstChild(e.objeto)
			local base = obj and obj.PrimaryPart
			if base and m then
				for _, d in obj:GetDescendants() do
					if d:IsA("Weld") and d.Name == "Pegada" then
						d:Destroy() -- solta da mão; as outras peças seguem a base pelas WeldConstraints
					end
				end
				base.Anchored = true
				local chao = m.Position.Y - m.Size.Y / 2
				table.insert(voos, {
					obj = obj, base = base, de = base.CFrame, inicio = e.t, dur = math.max(e.dur or 0.15, 1 / FPS),
					para = Vector3.new(m.Position.X, chao + 0.2, m.Position.Z), chao = chao, altura = e.altura or 0.3,
					giros = e.giros or 1, espatifar = e.objeto == "Banana",
				})
			end
		elseif t == "empurrar" then
			-- um Model do elenco (a cadeira) desliza até a marca girando, com um balanço para trás que volta ao chão
			local obj = elencoPasta and elencoPasta:FindFirstChild(e.quem)
			local m = marca(e.para)
			local base = obj and obj.PrimaryPart
			if base and m then
				local pecas = {}
				for _, d in obj:GetDescendants() do
					if d:IsA("BasePart") then
						d.Anchored = true
						table.insert(pecas, { d, base.CFrame:ToObjectSpace(d.CFrame) })
					end
				end
				local de = base.CFrame
				local alvo = CFrame.new(m.Position.X, de.Y, m.Position.Z) * CFrame.Angles(0, math.rad(e.giro or 0), 0) * de.Rotation
				-- beirada de baixo, atrás (lado +Z da peça): o eixo do tombo
				local eixo = alvo * CFrame.new(0, -base.Size.Y / 2, (e.lado or 1) * base.Size.Z / 2)
				table.insert(empurroes, { pecas = pecas, base = base, de = de, alvo = alvo, eixo = eixo,
					inicio = e.t, dur = math.max(e.dur or 0.35, 1 / FPS), tombar = math.rad(e.tombar or 15) * (e.lado or 1),
					pulo = e.altura or 0.25 })
			end
		end
		registrar(e, agora)
	end

	local function atualizarAtores(agora)
		for _, a in atores do
			if not a then continue end
			if a.andar then
				local w = a.andar
				local p = math.clamp((agora - w.inicio) / w.dur, 0, 1)
				local pos = w.de:Lerp(w.para, p)
				local dir = (w.para - w.de) * Vector3.new(1, 0, 1)
				a.raiz.CFrame = dir.Magnitude > 0.01 and CFrame.lookAt(pos, pos + dir) or CFrame.new(pos) * a.raiz.CFrame.Rotation
				if p >= 1 then
					a.andar = nil
					if a.faixa and a.faixaLaco then
						pararSequencia(a) -- só o ciclo de passos para; uma ação que já começou (tropeço) continua
					end
					a.de, a.deInicio = a.ultimaPose, agora
					a.acao, a.inicio = "parado", agora
				end
			end
			if a.faixa then -- a KeyframeSequence está no comando
				segurarFim(a, agora)
				continue
			end
			local ciclo = a.andar and a.andar.ciclo or 1
			local pose = poseDaAcao(ep, a.acao, agora - a.inicio, ciclo)
			if a.de and agora - a.deInicio < TRANSICAO then
				pose = misturar(a.de, pose, curva("suave", (agora - a.deInicio) / TRANSICAO))
			end
			a.ultimaPose = pose
			-- respiração (nunca fica congelado) e aceno de cabeça em cada bipe da fala
			local extra = {}
			for j, v in pose do extra[j] = { v[1], v[2], v[3] } end
			local resp = math.sin((agora + a.fase) * 2 * math.pi / 3)
			extra.tronco = extra.tronco or { 0, 0, 0 }
			extra.tronco[1] += 1.2 * resp
			extra.raiz = extra.raiz or { 0, 0, 0 }
			extra.raiz[2] += 0.025 * resp
			for _, b in a.bipes do
				local d = agora - b
				if d >= 0 and d < 0.25 then
					extra.cabeca = extra.cabeca or { 0, 0, 0 }
					extra.cabeca[1] += 5 * math.exp(-d / 0.07)
				end
			end
			aplicarPose(a, extra)
		end
	end

	-- Voo do adereço até a marca e o espatifo: tudo calculado pelo tempo, como o resto (trava 1).
	local VOO_PEDACO = 0.3
	local function atualizarObjetos(agora)
		for _, v in empurroes do
			local p = math.clamp((agora - v.inicio) / v.dur, 0, 1)
			if p > 0 and not v.parou then
				-- desliza com um pulinho e balança para trás (gira sobre a beirada de trás), voltando a pousar no chão
				local a = curva("sai", math.clamp(p / 0.6, 0, 1))
				local b = math.clamp(p / 0.85, 0, 1)
				local deslizando = v.de:Lerp(v.alvo, a) + Vector3.new(0, v.pulo * math.sin(math.pi * a), 0)
				local eixo = deslizando * v.alvo:ToObjectSpace(v.eixo)
				local cf = eixo * CFrame.Angles(v.tombar * math.sin(math.pi * b) * (1 - 0.5 * b), 0, 0) * eixo:ToObjectSpace(deslizando)
				for _, x in v.pecas do
					x[1].CFrame = cf * x[2]
				end
				if p >= 1 then v.parou = true end
			end
		end
		for _, v in voos do
			local p = math.clamp((agora - v.inicio) / v.dur, 0, 1)
			if not v.chegou then
				local pos = v.de.Position:Lerp(v.para, curva("entra", p)) + Vector3.new(0, v.altura * 4 * p * (1 - p), 0)
				local giro = CFrame.Angles(v.giros * 2 * math.pi * p, 0, v.giros * math.pi * p)
				v.base.CFrame = CFrame.new(pos) * v.de.Rotation * giro
			end
			if p >= 1 and not v.chegou then
				v.chegou = agora
				if v.espatifar then
					local Banana = require(script.Parent:WaitForChild("Banana"))
					v.obj:PivotTo(CFrame.new(Banana.ESCONDIDO))
					local pasta = elencoPasta and elencoPasta:FindFirstChild("Banana_Pedacos")
					v.pedacos = {}
					for i, d in Banana.PEDACOS do
						local peca = pasta and pasta:FindFirstChild(d[1])
						if peca then
							local yaw = (i * 47) % 360
							local deitado = d[2] == Enum.PartType.Cylinder and CFrame.Angles(0, 0, math.rad(90)) or CFrame.identity
							local espessura = d[2] == Enum.PartType.Cylinder and d[3].X or d[3].Y
							table.insert(v.pedacos, {
								peca = peca, altura = d[6], giros = d[7],
								fim = Vector3.new(v.para.X + d[5][1], v.chao + espessura / 2 + 0.01 * i, v.para.Z + d[5][2]),
								giroFim = CFrame.Angles(0, math.rad(yaw), 0) * deitado,
							})
						end
					end
				end
			end
			if v.pedacos then
				local q = math.clamp((agora - v.chegou) / VOO_PEDACO, 0, 1)
				local saida = Vector3.new(v.para.X, v.chao + 0.15, v.para.Z)
				for _, pd in v.pedacos do
					if pd.altura <= 0 then
						pd.peca.CFrame = CFrame.new(pd.fim) * pd.giroFim -- a mancha aparece de uma vez
					else
						local pos = saida:Lerp(pd.fim, curva("sai", q)) + Vector3.new(0, pd.altura * 4 * q * (1 - q), 0)
						local giro = CFrame.Angles(pd.giros * 2 * math.pi * (1 - q), pd.giros * math.pi * (1 - q), 0)
						pd.peca.CFrame = CFrame.new(pos) * giro * pd.giroFim
					end
				end
			end
		end
	end

	local function atualizarCamera(agora)
		if not camEstado then return end
		local c = camEstado
		local p = curva("suave", (agora - c.inicio) / math.max(c.dur, 1e-3))
		local desloc = Vector3.zero
		if c.mover == "empurrar" then desloc = Vector3.new(0, 0, -c.quanto * p)
		elseif c.mover == "recuar" then desloc = Vector3.new(0, 0, c.quanto * p)
		elseif c.mover == "subir" then desloc = Vector3.new(0, c.quanto * p, 0)
		elseif c.mover == "lateral" then desloc = Vector3.new(c.quanto * p, 0, 0)
		end
		local chicote = CFrame.identity
		if c.mover == "chicote" then
			-- como o celular virando de um lado para o outro no vídeo de referência: chega girando "quanto" graus
			-- e assenta em 0,25 s, com um balanço pequeno da mão depois
			local d = agora - c.inicio
			local resto = 1 - curva("sai", d / 0.25)
			chicote = CFrame.Angles(math.rad(-0.25 * c.quanto * resto), math.rad(c.quanto * resto), math.rad(0.3 * c.quanto * resto))
		end
		local cf = c.base * CFrame.new(desloc) * chicote * CFrame.Angles(0, 0, math.rad(c.inclinar))
		local i = 1
		while i <= #tremores do
			local tr = tremores[i]
			local d = agora - tr.inicio
			if tr.dur > 0 and d > tr.dur then
				table.remove(tremores, i)
			else
				-- a câmera na mão treme igual o plano todo; os outros começam fortes e somem
				local forca = (tr.def == TREMORES.mao or tr.dur <= 0) and 1 or (1 - d / tr.dur) ^ 2
				local f = tr.def.freq * d
				local s = tr.semente
				local n = function(k) return math.noise(s + k, f) end
				cf = cf * CFrame.new(n(1) * tr.def.pos * forca, n(2) * tr.def.pos * forca, 0)
					* CFrame.Angles(math.rad(n(3) * tr.def.giro * forca), math.rad(n(4) * tr.def.giro * forca), math.rad(n(5) * tr.def.giro * forca))
				i += 1
			end
		end
		camera.CFrame = cf
		camera.FieldOfView = c.fov
		-- Em Play a câmera do servidor não chega ao cliente: o cliente pode seguir estes dois atributos
		-- (é assim que o Claude grava o ensaio pelo MCP; no Run/F8 eles não fazem diferença).
		workspace:SetAttribute("BloxCameraCF", cf)
		workspace:SetAttribute("BloxCameraFOV", c.fov)
	end

	-- Preparação: o que acontece no tempo 0 já vale antes da claquete (o pré-rolo mostra a cena parada).
	camera.CameraType = Enum.CameraType.Scriptable
	for _, e in ep.eventos do
		if e.t <= 0 and (e.tipo == "camera" or e.tipo == "clima" or e.tipo == "posicionar" or e.tipo == "rosto") then
			executar(e, 0)
		end
	end
	atualizarCamera(0)
	atualizarAtores(0)

	print(("BLOX|%s|INICIO|%s|%.3f"):format(ep.episodio, "claquete", os.clock()))
	local zero = Claquete.Bater(camera, 6) + ep.preRolo
	local proximo = 1
	local terminou = false
	local ultimo = os.clock()
	local conexao
	conexao = RunService.PreSimulation:Connect(function()
		local relogio = os.clock()
		local agora = relogio - zero
		if relogio - ultimo > 1.5 / FPS and agora > 0 then
			print(("BLOX|%s|TRANCO|%.4f|%.1f"):format(ep.episodio, agora, (relogio - ultimo) * 1000))
		end
		ultimo = relogio
		while proximo <= #ep.eventos and ep.eventos[proximo].t <= agora do
			local e = ep.eventos[proximo]
			proximo += 1
			if e.tipo == "fim" then
				terminou = true
				registrar(e, agora)
			elseif not (e.t <= 0 and (e.tipo == "camera" or e.tipo == "clima" or e.tipo == "posicionar" or e.tipo == "rosto")) then
				local ok, erro = pcall(executar, e, agora)
				if not ok then
					warn(("BloxAnimator: evento %d (%s) falhou: %s"):format(e.id, e.tipo, tostring(erro)))
				end
			end
		end
		atualizarCamera(math.max(agora, 0))
		atualizarAtores(math.max(agora, 0))
		atualizarObjetos(math.max(agora, 0))
	end)
	while not terminou do
		task.wait()
	end
	conexao:Disconnect()
	Claquete.Bater(camera, 6)
	print(("BLOX|%s|FIM|claquete|%.4f"):format(ep.episodio, os.clock() - zero))
end

-- Para o Editor de Animação: cria uma KeyframeSequence com uma ação da biblioteca, para ajustar à mão e salvar com
-- outro nome (o episódio usa "ks:<Nome>"). Só ações que não são ciclos.
function Diretor.ExportarAcao(ep, nomeAcao, modelo)
	local acao = ep.acoes[nomeAcao]
	assert(acao and not acao.ciclo, "ação inexistente ou ciclo: " .. tostring(nomeAcao))
	local a = prepararAtor(modelo)
	local ks = Instance.new("KeyframeSequence")
	ks.Name = nomeAcao
	for _, chave in acao.chaves do
		local kf = Instance.new("Keyframe")
		kf.Time = chave.q / FPS
		kf.Parent = ks
		local pose = ep.poses[chave.pose]
		aplicarPose(a, pose)
		local function poseDe(parte, pai)
			local p = Instance.new("Pose")
			p.Name = parte.Name
			p.Parent = pai
			return p
		end
		local raiz = poseDe(a.raiz, kf)
		local torso = modelo:FindFirstChild("Torso")
		local pTorso = poseDe(torso, raiz)
		pTorso.CFrame = a.juntas.tronco and a.juntas.tronco.motor.Transform or CFrame.identity
		for nome, j in a.juntas do
			if nome ~= "tronco" then
				local p = poseDe(j.motor.Part1, pTorso)
				p.CFrame = j.motor.Transform
				local estilo = (chave.curva == "seco" and Enum.PoseEasingStyle.Constant) or Enum.PoseEasingStyle.Cubic
				p.EasingStyle = estilo
			end
		end
	end
	ks.Parent = ServerStorage:FindFirstChild("BloxAnimator_Animacoes") or (function()
		local f = Instance.new("Folder")
		f.Name = "BloxAnimator_Animacoes"
		f.Parent = ServerStorage
		return f
	end)()
	for _, j in a.juntas do
		j.motor.Transform = CFrame.identity
	end
	print("BloxAnimator: ação exportada para ServerStorage.BloxAnimator_Animacoes." .. nomeAcao)
	return ks
end

return Diretor
