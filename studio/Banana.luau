--!nonstrict
-- Adereço do episódio da banana: banana meio descascada presa na mão de um personagem e os pedaços que espatifam no
-- chão (evento "objeto" do Diretor). Tudo fica dentro de workspace.BloxAnimator_Elenco, para o GravadorCena anotar
-- cada peça; os pedaços esperam escondidos debaixo do mapa até a banana bater no chão.
--
-- Onde fica no place: ServerStorage.BloxAnimator.Banana (este ModuleScript).
-- Uso (barra de comandos, modo edição):
--   require(game.ServerStorage.BloxAnimator.Banana).Montar("Bubba", "Left Arm")
--   require(game.ServerStorage.BloxAnimator.Banana).Tirar("Bubba")

local Banana = {}

Banana.ESCONDIDO = Vector3.new(0, -60, 0)
Banana.ESCALA = 1.15
-- ângulo da banana na mão: -90 = reto para a frente do braço; -32 = inclinada para o rosto quando o braço sobe a 60°
Banana.PEGADA = -32

local AMARELO = Color3.fromRGB(250, 212, 58)
local AMARELO_ESCURO = Color3.fromRGB(226, 178, 40)
local CREME = Color3.fromRGB(252, 242, 204)
local MARROM = Color3.fromRGB(96, 66, 40)

local function peca(pai, nome, forma, tamanho, cor, cf)
	local p = Instance.new("Part")
	p.Name = nome
	p.Shape = forma
	p.Size = tamanho
	p.Color = cor
	p.Material = Enum.Material.SmoothPlastic
	p.CFrame = cf
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
	p.Anchored = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = pai
	return p
end

-- Cilindro do Roblox tem o eixo em X; este gira o eixo para Y.
local EIXO_Y = CFrame.Angles(0, 0, math.rad(90))

-- Monta a banana no espaço local: origem no punho, +Y para a ponta.
local function montarBanana(base: CFrame)
	local m = Instance.new("Model")
	m.Name = "Banana"
	local casca = peca(m, "Casca", Enum.PartType.Cylinder, Vector3.new(0.78, 0.42, 0.42), AMARELO, base * CFrame.new(0, 0.12, 0) * EIXO_Y)
	m.PrimaryPart = casca
	peca(m, "Talo", Enum.PartType.Block, Vector3.new(0.13, 0.2, 0.13), MARROM, base * CFrame.new(0, -0.36, 0))
	peca(m, "Fruta", Enum.PartType.Cylinder, Vector3.new(0.62, 0.33, 0.33), CREME, base * CFrame.new(0, 0.78, 0) * EIXO_Y)
	peca(m, "Ponta", Enum.PartType.Ball, Vector3.new(0.33, 0.33, 0.33), CREME, base * CFrame.new(0, 1.09, 0))
	-- três tiras de casca penduradas, abertas para fora
	for i = 0, 2 do
		local giro = CFrame.Angles(0, math.rad(i * 120 + 30), 0)
		local dobradica = base * giro * CFrame.new(0, 0.5, -0.17)
		peca(m, "Tira" .. (i + 1), Enum.PartType.Block, Vector3.new(0.22, 0.56, 0.05), i == 1 and AMARELO_ESCURO or AMARELO,
			dobradica * CFrame.Angles(math.rad(-28), 0, 0) * CFrame.new(0, -0.27, 0))
	end
	-- tamanho de desenho animado: maior que uma banana de verdade na mão de um R6, para ler bem no celular
	m.WorldPivot = base
	m:ScaleTo(Banana.ESCALA)
	for _, p in m:GetChildren() do
		if p ~= casca then
			local w = Instance.new("WeldConstraint")
			w.Part0, w.Part1 = casca, p
			w.Parent = p
		end
	end
	return m
end

-- Pedaços do espatifo: posições finais em volta do ponto de impacto (em studs, no plano do chão) e quanto sobem.
Banana.PEDACOS = {
	-- nome, forma, tamanho, cor, destino {x, z}, altura do voo, giros
	{ "Mancha", Enum.PartType.Cylinder, Vector3.new(0.06, 1.7, 1.25), CREME, { 0, 0 }, 0, 0 },
	{ "Respingo1", Enum.PartType.Cylinder, Vector3.new(0.05, 0.45, 0.45), CREME, { 1.25, 0.35 }, 0.9, 0 },
	{ "Respingo2", Enum.PartType.Cylinder, Vector3.new(0.05, 0.32, 0.32), CREME, { -1.05, 0.6 }, 0.8, 0 },
	{ "Respingo3", Enum.PartType.Cylinder, Vector3.new(0.05, 0.38, 0.38), CREME, { 0.3, -1.2 }, 1.0, 0 },
	{ "Pedaco1", Enum.PartType.Ball, Vector3.new(0.34, 0.34, 0.34), CREME, { 0.95, -0.55 }, 1.4, 2 },
	{ "Pedaco2", Enum.PartType.Ball, Vector3.new(0.28, 0.28, 0.28), CREME, { -0.85, -0.4 }, 1.2, 2 },
	{ "Pedaco3", Enum.PartType.Block, Vector3.new(0.32, 0.22, 0.26), CREME, { -0.3, 1.15 }, 1.6, 3 },
	{ "Pedaco4", Enum.PartType.Ball, Vector3.new(0.22, 0.22, 0.22), CREME, { 1.5, 0.9 }, 1.1, 2 },
	{ "Pedaco5", Enum.PartType.Block, Vector3.new(0.24, 0.18, 0.2), CREME, { -1.45, -0.15 }, 1.3, 3 },
	{ "CascaChao", Enum.PartType.Block, Vector3.new(0.5, 0.07, 0.72), AMARELO, { 0.15, 0.25 }, 0.5, 1 },
	{ "TiraChao1", Enum.PartType.Block, Vector3.new(0.2, 0.05, 0.6), AMARELO, { 0.6, 0.55 }, 0.7, 1 },
	{ "TiraChao2", Enum.PartType.Block, Vector3.new(0.2, 0.05, 0.6), AMARELO_ESCURO, { -0.45, 0.7 }, 0.8, 1 },
	{ "TaloChao", Enum.PartType.Block, Vector3.new(0.13, 0.2, 0.13), MARROM, { 0.45, -0.1 }, 0.6, 2 },
}

function Banana.Tirar(quem)
	local elenco = workspace:FindFirstChild("BloxAnimator_Elenco")
	local ator = elenco and elenco:FindFirstChild(quem)
	local b = ator and ator:FindFirstChild("Banana")
	if b then b:Destroy() end
	local p = elenco and elenco:FindFirstChild("Banana_Pedacos")
	if p then p:Destroy() end
end

-- Põe a banana na mão (peça do braço, "Left Arm" ou "Right Arm") e cria os pedaços escondidos.
function Banana.Montar(quem, bracoNome, modelo)
	local elenco = workspace:WaitForChild("BloxAnimator_Elenco")
	local ator = modelo or elenco:FindFirstChild(quem)
	assert(ator, "personagem ausente: " .. tostring(quem))
	local velho = ator:FindFirstChild("Banana")
	if velho then velho:Destroy() end
	local braco = ator:FindFirstChild(bracoNome or "Left Arm")
	assert(braco, "braço ausente: " .. tostring(bracoNome))
	-- punho: base do braço, a banana sai para a frente do braço (o -Z dele quando está caído)
	local punho = braco.CFrame * CFrame.new(0, -0.85, -0.12) * CFrame.Angles(math.rad(Banana.PEGADA), 0, 0)
	local b = montarBanana(punho)
	local solda = Instance.new("Weld")
	solda.Name = "Pegada"
	solda.Part0 = braco
	solda.Part1 = b.PrimaryPart
	solda.C0 = braco.CFrame:ToObjectSpace(b.PrimaryPart.CFrame)
	solda.Parent = b.PrimaryPart
	b:SetAttribute("Mao", braco.Name)
	b.Parent = ator

	if not modelo then
		Banana.CriarPedacos(elenco)
	end
	return b
end

-- Pedaços do espatifo, escondidos debaixo do mapa até a banana bater no chão.
function Banana.CriarPedacos(elenco)
	local pasta = elenco:FindFirstChild("Banana_Pedacos")
	if pasta then pasta:Destroy() end
	pasta = Instance.new("Model")
	pasta.Name = "Banana_Pedacos"
	for _, d in Banana.PEDACOS do
		local cf = CFrame.new(Banana.ESCONDIDO)
		if d[2] == Enum.PartType.Cylinder then
			cf = cf * CFrame.Angles(0, 0, math.rad(90)) -- disco deitado no chão
		end
		local p = peca(pasta, d[1], d[2], d[3], d[4], cf)
		p.Anchored = true
	end
	pasta.Parent = elenco
	return pasta
end

-- Cadeira empurrada quando o Bubba levanta com raiva. É a cadeira do place marcada com o atributo
-- BloxAdereco = "Cadeira_Banana" (a sul da mesa da cozinha). No Play ela passa para o elenco, num Model "Cadeira",
-- para o GravadorCena anotar as peças; o place salvo não muda.
Banana.ATRIBUTO_CADEIRA = "Cadeira_Banana"

function Banana.AcharCadeira()
	local mapa = workspace:FindFirstChild("BloxAnimator_Mapa")
	for _, d in (mapa and mapa:GetDescendants() or {}) do
		if d:IsA("BasePart") and d:GetAttribute("BloxAdereco") == Banana.ATRIBUTO_CADEIRA then
			return d
		end
	end
	return nil
end

-- copia = true: põe uma cópia no elenco (render no modo edição) e devolve a original; senão muda a própria cadeira.
function Banana.TrazerCadeira(elenco, copia)
	local original = Banana.AcharCadeira()
	if not original then
		warn("BloxAnimator: nenhuma peça com BloxAdereco = " .. Banana.ATRIBUTO_CADEIRA)
		return nil
	end
	local velho = elenco:FindFirstChild("Cadeira")
	if velho then velho:Destroy() end
	local m = Instance.new("Model")
	m.Name = "Cadeira"
	local peca = copia and original:Clone() or original
	peca.Parent = m
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then d.Anchored = true end
	end
	m.PrimaryPart = peca
	m.Parent = elenco
	return original
end

return Banana
