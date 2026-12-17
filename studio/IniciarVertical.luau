return function()
local s=game.ServerStorage
local b=s.BloxAnimator
local h=game:GetService("HttpService")
local old=h.HttpEnabled
local chair=require(b.Banana).AcharCadeira()
local labels={}
for i,p in chair:GetChildren() do labels[p]=p.Name p.Name="Suporte"..i end
h.HttpEnabled=true
workspace:SetAttribute("Erro60",nil)
workspace:SetAttribute("Fim60",nil)
workspace:SetAttribute("Progresso60",-1)
task.spawn(function()
 local ok,err=pcall(function()
  require(b.RenderVertical:Clone()).Comecar()
  repeat task.wait(.25) until workspace:GetAttribute("Fim60") or workspace:GetAttribute("Erro60")
 end)
 h.HttpEnabled=old
 for p,label in labels do p.Name=label end
 if not ok then warn(err) end
end)
return "Render iniciado"
end
