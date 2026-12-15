-- Renderização quadro a quadro: refaz no modo edição a cena anotada pelo studio/GravadorCena.luau e pede ao
-- montagem/renderizar_cena.py uma foto da área do jogo em cada quadro. Fica em ServerStorage.BloxAnimator.RenderizarCena.
--
-- Uso (pelo MCP, no modo edição, com o renderizar_cena.py aberto):
--   require(game.ServerStorage.BloxAnimator.RenderizarCena).Comecar(60)
--   Comecar(60, quadro): só do quadro dado em diante (render parcial; o montagem/emendar_render.py diz qual quadro e
--   o renderizar_cena.py emenda no render anterior).
-- Roda em segundo plano; o andamento fica em _G.BloxRender ("quadro 120/1020", "pronto", "erro: ...").
--
-- O que muda no place enquanto renderiza, e é desfeito no fim (também se der erro): o elenco original vai para
-- ServerStorage.BloxRender_Guarda e uma cópia sem juntas, ancorada, ocupa o lugar; a câmera do editor é movida.
-- Nada disso é salvo: não salve o place enquanto _G.BloxRender não disser "pronto".

local ContentProvider = game:GetService("ContentProvider")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")
local Selection = game:GetService("Selection")
local ServerStorage = game:GetService("ServerStorage")

local Render = {}

local URL = "http://127.0.0.1:8767"
local ESPERA = 3 -- quadros do Studio entre pôr a cena e fotografar (a imagem leva 1 a 2 quadros para chegar à tela)
local ESPERA_CORTE = 3 -- espera mínima no 1º quadro de cada plano; depois, até a imagem parar de mudar (/estavel)

local function cfDe(a, i: number): CFrame
	return CFrame.new(a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 5], a[i + 6], a[i + 7], a[i + 8], a[i + 9], a[i + 10], a[i + 11])
end

local function esperarQuadros(n: number)
	-- RenderStepped conta quadros desenhados; fora de foco o Studio desenha menos do que calcula (Heartbeat)
	for _ = 1, n do
		RunService.RenderStepped:Wait()
	end
end

local function pedir(rota: string, corpo: string?): string
	return HttpService:PostAsync(URL .. rota, corpo or "", Enum.HttpContentType.TextPlain)
end

local function renderizar(fps: number, desde: number?)
	_G.BloxRender = "baixando a cena"
	local dados = HttpService:JSONDecode(HttpService:GetAsync(URL .. "/dados"))
	local amostras, nomes = dados.amostras, dados.pecas
	assert(#amostras > 10, "cena vazia: rode o episódio em Play com BloxGravarCena antes")

	local elenco = workspace:FindFirstChild("BloxAnimator_Elenco")
	assert(elenco, "falta workspace.BloxAnimator_Elenco")
	Selection:Set({})

	-- cópia do elenco sem juntas e ancorada: cada peça vai exatamente para onde estava no ensaio
	local copia = elenco:Clone()
	-- adereços montados só no Play (studio/Banana.luau): a cópia precisa ter as mesmas peças que o ensaio gravou
	local pastaBlox = ServerStorage:FindFirstChild("BloxAnimator") -- o módulo roda de uma cópia (sem script.Parent)
	-- uma cópia: no modo edição o require guarda o módulo da 1ª vez, mesmo depois de trocar o código
	local modBanana = pastaBlox and pastaBlox:FindFirstChild("Banana")
	modBanana = modBanana and modBanana:Clone()
	local comPedacos = false
	for _, nome in nomes do
		local quem = string.match(nome, "^([^/]+)/Banana/")
		if quem and modBanana and copia:FindFirstChild(quem) and not copia[quem]:FindFirstChild("Banana") then
			require(modBanana).Montar(quem, "Right Arm", copia[quem])
		end
		comPedacos = comPedacos or string.match(nome, "^Banana_Pedacos/") ~= nil
	end
	if comPedacos and modBanana and not copia:FindFirstChild("Banana_Pedacos") then
		require(modBanana).CriarPedacos(copia)
	end
	-- cadeira empurrada: uma cópia entra no elenco e a original sai do mapa enquanto renderiza
	local cadeiraOriginal, cadeiraPai
	for _, nome in nomes do
		if string.match(nome, "^Cadeira/") and modBanana and not copia:FindFirstChild("Cadeira") then
			cadeiraOriginal = require(modBanana).TrazerCadeira(copia, true)
			cadeiraPai = cadeiraOriginal and cadeiraOriginal.Parent
			break
		end
	end
	for _, d in copia:GetDescendants() do
		if d:IsA("JointInstance") or d:IsA("WeldConstraint") or d:IsA("Script") or d:IsA("LocalScript") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = true
		elseif d:IsA("Humanoid") then
			d.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			d.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		end
	end
	local guarda = Instance.new("Folder")
	guarda.Name = "BloxRender_Guarda"
	guarda.Parent = ServerStorage
	elenco.Parent = guarda
	copia.Parent = workspace

	if cadeiraOriginal then cadeiraOriginal.Parent = guarda end
	local function desfazer()
		if copia then copia:Destroy() end
		if elenco then elenco.Parent = workspace end
		if cadeiraOriginal then cadeiraOriginal.Parent = cadeiraPai end
		guarda:Destroy()
	end

	local ok, erro = pcall(function()
		local pecas, faltam = table.create(#nomes), 0
		for i, nome in nomes do
			local x: Instance? = copia
			for parte in string.gmatch(nome, "[^/]+") do
				x = x and x:FindFirstChild(parte)
			end
			pecas[i] = x
			if not x then faltam += 1 end
		end
		local rostos = {}
		for i, nome in dados.rostos do
			local x: Instance? = copia
			for parte in string.gmatch(nome, "[^/]+") do
				x = x and x:FindFirstChild(parte)
			end
			rostos[i] = x
		end

		-- roupas carregadas e montadas de novo (evita o personagem cinza, ver CameraDoEpisodio)
		local roupas, imagens = {}, {}
		for _, d in copia:GetDescendants() do
			if d:IsA("Shirt") or d:IsA("Pants") then
				table.insert(roupas, { d, d.Parent })
			end
			if d:IsA("Shirt") or d:IsA("Pants") or d:IsA("Decal") then
				table.insert(imagens, d)
			end
		end
		for _, tr in dados.trocas do
			local img = Instance.new("Decal")
			img.Texture = tr[3]
			table.insert(imagens, img)
		end
		ContentProvider:PreloadAsync(imagens)
		for _, r in roupas do r[1].Parent = nil end
		esperarQuadros(10)
		for _, r in roupas do r[1].Parent = r[2] end

		-- claquete: a mesma peça branca do Claquete.luau, colada na câmera
		local camera = workspace.CurrentCamera
		local claquete = Instance.new("Part")
		claquete.Name = "BloxRender_Claquete"
		claquete.Anchored, claquete.CanCollide, claquete.CanQuery, claquete.CastShadow = true, false, false, false
		claquete.Color = Color3.new(1, 1, 1)
		local tela = Instance.new("SurfaceGui")
		tela.Face, tela.LightInfluence, tela.AlwaysOnTop = Enum.NormalId.Back, 0, true
		tela.Parent = claquete
		local branco = Instance.new("Frame")
		branco.Size, branco.BackgroundColor3, branco.BorderSizePixel = UDim2.fromScale(1, 1), Color3.new(1, 1, 1), 0
		branco.Parent = tela
		claquete.Parent = copia

		local listaPecas, listaCF = {}, {}
		local function porCena(t: number)
			-- acha as duas amostras em volta de t e mistura
			local lo, hi = 1, #amostras
			while hi - lo > 1 do
				local meio = (lo + hi) // 2
				if amostras[meio][1] <= t then lo = meio else hi = meio end
			end
			local a, b = amostras[lo], amostras[hi]
			local k = math.clamp((t - a[1]) / math.max(b[1] - a[1], 1e-6), 0, 1)
			table.clear(listaPecas)
			table.clear(listaCF)
			for i, p in pecas do
				if p then
					local j = 16 + (i - 1) * 12
					table.insert(listaPecas, p)
					table.insert(listaCF, cfDe(a, j):Lerp(cfDe(b, j), k))
				end
			end
			workspace:BulkMoveTo(listaPecas, listaCF, Enum.BulkMoveMode.FireCFrameChanged)
			camera.CameraType = Enum.CameraType.Scriptable
			camera.CFrame = cfDe(a, 4):Lerp(cfDe(b, 4), k)
			camera.FieldOfView = a[3] + (b[3] - a[3]) * k
			for _, tr in dados.trocas do
				if tr[1] <= t and rostos[tr[2]] then
					rostos[tr[2]].Texture = tr[3]
				end
			end
			-- claquete pela amostra mais próxima (é liga/desliga)
			local perto = (k < 0.5) and a or b
			local altura = 2 * 0.5 * math.tan(math.rad(camera.FieldOfView) / 2)
			local prop = camera.ViewportSize.X / math.max(camera.ViewportSize.Y, 1)
			claquete.Size = Vector3.new(altura * prop * 3, altura * 3, 0.05)
			claquete.CFrame = camera.CFrame * CFrame.new(0, 0, -0.5)
			claquete.Transparency = perto[2] == 1 and 0 or 1
			tela.Enabled = perto[2] == 1
		end

		-- calibração: tela toda branca para o renderizar_cena.py achar a área do jogo
		_G.BloxRender = "calibrando"
		porCena(amostras[1][1])
		claquete.Transparency, tela.Enabled = 0, true
		esperarQuadros(20)
		local resp = pedir(desde and ("/calibrar?desde=" .. desde) or "/calibrar")
		assert(string.sub(resp, 1, 2) == "ok", "calibração: " .. resp)

		local t0, t1 = amostras[1][1], amostras[#amostras][1]
		local total = math.floor((t1 - t0) * fps)
		local ultimaPos = nil
		for q = desde or 0, total do
			porCena(t0 + q / fps)
			esperarQuadros(ESPERA)
			-- corte de câmera: o Roblox remonta a roupa na resolução da nova distância e o personagem fica cinza
			-- por alguns segundos. Espera a roupa ficar pronta antes da foto (aqui o tempo do vídeo não anda).
			local pos = camera.CFrame.Position
			if ultimaPos == nil or (pos - ultimaPos).Magnitude > 1.5 then
				-- espera um mínimo e depois até duas fotos seguidas iguais (a roupa terminou), no máximo 40 s
				local inicio, seguidas = os.clock(), 0
				task.wait(ESPERA_CORTE)
				pedir("/estavel")
				while seguidas < 2 and os.clock() - inicio < 40 do
					task.wait(1)
					local r = pedir("/estavel")
					seguidas = (r == "sim") and seguidas + 1 or 0
					_G.BloxRender = ("quadro %d/%d: esperando a roupa (%s)"):format(q, total, r)
				end
			end
			ultimaPos = pos
			pedir("/quadro?i=" .. q)
			_G.BloxRender = ("quadro %d/%d"):format(q, total)
		end
		_G.BloxRender = "fechando o vídeo"
		_G.BloxRender = "pronto: " .. pedir("/fim") .. (faltam > 0 and (" (" .. faltam .. " peças não achadas)") or "")
	end)
	desfazer()
	if not ok then
		_G.BloxRender = "erro: " .. tostring(erro)
		pcall(pedir, "/fim")
	end
end

function Render.Comecar(fps: number?, desde: number?)
	_G.BloxRender = "começando"
	task.spawn(renderizar, fps or 60, desde)
end

return Render
