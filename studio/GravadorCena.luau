-- Gravador da cena: anota, a cada quadro do servidor, onde está cada peça do elenco, a câmera, o rosto de cada
-- personagem e se a claquete está na tela. Fica em ServerStorage.BloxAnimator.GravadorCena.
--
-- Por que existe (docs/08): gravar a tela do Studio em tempo real repete e perde quadros (o Studio baixa o FPS fora
-- de foco, a captura do OBS não acompanha). Com o que este gravador anota, o studio/RenderizarCena.luau refaz a cena
-- quadro a quadro no modo edição e o montagem/renderizar_cena.py fotografa cada quadro: nenhum quadro se repete.
--
-- Ligado pelo RodarEpisodio quando o workspace tem o atributo BloxGravarCena = true. No fim manda tudo para o
-- servidor local do renderizar_cena.py (http://127.0.0.1:8767), que precisa estar aberto.

local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")

local Gravador = {}

local URL = "http://127.0.0.1:8767"
local POR_ENVIO = 120 -- amostras por pedido HTTP (cada pedido fica bem abaixo do limite do Roblox)

local function caminho(raiz: Instance, inst: Instance): string
	local nomes = {}
	local x: Instance? = inst
	while x and x ~= raiz do
		table.insert(nomes, 1, x.Name)
		x = x.Parent
	end
	return table.concat(nomes, "/")
end

local function r(x: number): number
	return math.round(x * 1e5) / 1e5
end

local function poe(linha, cf: CFrame)
	for _, v in { cf:GetComponents() } do
		table.insert(linha, r(v))
	end
end

-- Começa a anotar. Devolve a função que para e envia.
function Gravador.Iniciar(episodio: string)
	local elenco = workspace:WaitForChild("BloxAnimator_Elenco")
	local pecas, nomes = {}, {}
	for _, d in elenco:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(pecas, d)
			table.insert(nomes, caminho(elenco, d))
		end
	end
	local rostos, nomesRosto, ultimo = {}, {}, {}
	for _, m in elenco:GetChildren() do
		local cab = m:FindFirstChild("Head")
		local dec = cab and (cab:FindFirstChild("face") or cab:FindFirstChildOfClass("Decal"))
		if dec and dec:IsA("Decal") then
			table.insert(rostos, dec)
			table.insert(nomesRosto, caminho(elenco, dec))
		end
	end

	local amostras, trocas = {}, {}
	local con = RunService.Heartbeat:Connect(function()
		local agora = os.clock()
		local cf = workspace:GetAttribute("BloxCameraCF")
		local fov = workspace:GetAttribute("BloxCameraFOV")
		if typeof(cf) ~= "CFrame" then
			cf = workspace.CurrentCamera.CFrame
		end
		local linha = { agora, workspace:FindFirstChild("Claquete") and 1 or 0, typeof(fov) == "number" and fov or 70 }
		poe(linha, cf)
		for _, p in pecas do
			poe(linha, p.CFrame)
		end
		table.insert(amostras, linha)
		for i, dec in rostos do
			if ultimo[i] ~= dec.Texture then
				ultimo[i] = dec.Texture
				table.insert(trocas, { agora, i, dec.Texture })
			end
		end
	end)

	return function()
		con:Disconnect()
		local function enviar(rota, corpo)
			local ok, erro = pcall(function()
				HttpService:PostAsync(URL .. rota, HttpService:JSONEncode(corpo), Enum.HttpContentType.ApplicationJson)
			end)
			if not ok then
				warn("GravadorCena: não consegui enviar para " .. URL .. rota .. ": " .. tostring(erro))
			end
			return ok
		end
		if not enviar("/dados/inicio", { episodio = episodio, pecas = nomes, rostos = nomesRosto, trocas = trocas }) then
			return
		end
		for i = 1, #amostras, POR_ENVIO do
			enviar("/dados/parte", table.move(amostras, i, math.min(i + POR_ENVIO - 1, #amostras), 1, {}))
		end
		enviar("/dados/fim", { amostras = #amostras })
		print(("BLOX|%s|CENA|%d amostras|%d peças"):format(episodio, #amostras, #pecas))
	end
end

return Gravador
