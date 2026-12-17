local ContentProvider = game:GetService("ContentProvider")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")
local Selection = game:GetService("Selection")
local ServerStorage = game:GetService("ServerStorage")

local Render = {}

local URL = "http://127.0.0.1:8767"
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

local function renderizar(fps: number)
	_G.BloxRender = "baixando a cena"
	assert(workspace.CurrentCamera.ViewportSize==Vector2.new(1920,1080),"Viewport precisa ter 1920 x 1080")
 local dados = HttpService:JSONDecode(HttpService:GetAsync(URL .. "/dados"))
	local amostras, nomes = dados.amostras, dados.pecas
	assert(#amostras > 10, "cena vazia: rode o episódio em Play com BloxGravarCena antes")

	local before=workspace.CurrentCamera
 local cf0,fov0,mode=before.CFrame,before.FieldOfView,before.CameraType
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
        before.CFrame,before.FieldOfView,before.CameraType=cf0,fov0,mode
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
					local aa,bb=cfDe(a,j),cfDe(b,j) table.insert(listaCF,aa:Lerp(bb,(aa.Position-bb.Position).Magnitude>3 and 0 or k))
				end
			end
			workspace:BulkMoveTo(listaPecas, listaCF, Enum.BulkMoveMode.FireCFrameChanged)
			camera.CameraType = Enum.CameraType.Scriptable
			local cut=(cfDe(a,4).Position-cfDe(b,4).Position).Magnitude>1.5
 camera.CFrame = cfDe(a, 4):Lerp(cfDe(b, 4), cut and 0 or k)
			camera.FieldOfView = a[3] + (b[3] - a[3]) * k
			for _, tr in dados.trocas do
				if tr[1] <= t and rostos[tr[2]] then
					rostos[tr[2]].Texture = tr[3]
				end
			end
			-- claquete pela amostra mais próxima (é liga/desliga)
			local perto = {0,0}
			local altura = 2 * 0.5 * math.tan(math.rad(camera.FieldOfView) / 2)
			local prop = camera.ViewportSize.X / math.max(camera.ViewportSize.Y, 1)
			claquete.Size = Vector3.new(altura * prop * 3, altura * 3, 0.05)
			claquete.CFrame = camera.CFrame * CFrame.new(0, 0, -0.5)
			claquete.Transparency = perto[2] == 1 and 0 or 1
			tela.Enabled = perto[2] == 1
		end

		local cfg=HttpService:JSONDecode(HttpService:GetAsync(URL.."/config"))
        local last=0
        local prev=-10
        local zero=amostras[1][1]+cfg.zero
        local function draw(q)
            local t=zero+q/fps
            if q<12 then t=zero+(q+5*(1-q/12)^2)/fps end
            porCena(t)
        end
        for i,start in cfg.cuts do
            local stop=(cfg.cuts[i+1] or cfg.frames)-1
            local settled=nil
            for q=start,stop do
                if cfg.need[q+1] then
                    if not settled then
                        draw(math.min(start+12,stop))
                        settled=camera.CFrame
                    end
                    draw(q)
                    if start>0 and q-start<12 then
                        camera.CFrame=camera.CFrame:Lerp(settled,0.88*(1-(q-start)/12)^2)
                    end
                    local dog=cfg.dog[i]
                    if dog then
                        camera.CFrame=camera.CFrame*CFrame.Angles(math.rad(-10),0,0)
                        camera.FieldOfView=78
                    end
                    local f=math.tan(math.rad(camera.FieldOfView)/2)
                    local offset=if dog then -46 else 15
                    camera.CFrame=camera.CFrame*CFrame.Angles(0,-math.atan(offset*f/370),math.pi/2)
                    camera.FieldOfView=math.deg(2*math.atan(f*9/16))
                    if q==start or prev+1~=q then task.wait(cfg.settle) end
                    esperarQuadros(2)
                    local delay=cfg.interval-(os.clock()-last)
                    if delay>0 then task.wait(delay) end
                    last=os.clock()
                    local reply=pedir("/frame?i="..q)
                    assert(reply=="ok",reply)
                    prev=q
                    if q%30==0 then workspace:SetAttribute("Progresso60",q) end
                end
            end
        end
        pedir("/fim")
        workspace:SetAttribute("Fim60",true)
 end)
	desfazer()
	if not ok then
		workspace:SetAttribute("Erro60",tostring(erro))
		warn(erro)
	end
end

function Render.Comecar()
	_G.BloxRender = "começando"
	task.spawn(function() local ok,e=pcall(renderizar,60) if not ok then workspace:SetAttribute("Erro60",tostring(e)) end end)
end

return Render


