-- Generated configuration is prepended by build.py.
local p=assert(resolve:GetProjectManager():GetCurrentProject())
assert(p:GetName()==cfg.project,"Projeto diferente do pedido")
local m=p:GetMediaPool()
for i=1,p:GetTimelineCount() do
  assert(p:GetTimelineByIndex(i):GetName()~=cfg.timeline,"Timeline existente. Verificar antes de repetir.")
end
local function folder(parent,name)
  for _,x in ipairs(parent:GetSubFolderList()) do
    if x:GetName()==name then return x end
  end
  return assert(m:AddSubFolder(parent,name))
end
local base=folder(folder(folder(m:GetRootFolder(),"Manhwa"),cfg.title),cfg.chapter)
local version=folder(base,cfg.timeline)
local function ingest(name,files)
  local bin=folder(version,name)
  assert(#bin:GetClipList()==0,"Importação parcial existente. Inspecionar antes de continuar.")
  if #files>0 then
    m:SetCurrentFolder(bin)
    assert(m:ImportMedia(files))
    assert(#bin:GetClipList()==#files,"Número de ficheiros inesperado em "..name)
  end
  return bin
end
local vertical=ingest("Verticais",cfg.vertical)
ingest("Originais",cfg.orig)
ingest("Recortes",cfg.cuts)
local music=ingest("Musicas",cfg.audio)
m:SetCurrentFolder(folder(version,"Timelines"))
local t=assert(m:ImportTimelineFromFile(cfg.xml,{timelineName=cfg.timeline,importSourceClips=false,sourceClipsFolders={vertical}}))
assert(t:GetName()==cfg.timeline)
if p:GetCurrentTimeline():GetName()~=cfg.timeline then assert(p:SetCurrentTimeline(t)) end
local shots=t:GetItemListInTrack("video",1)
assert(#shots==#cfg.frames and tonumber(t:GetSetting("timelineFrameRate"))==30)
assert(tonumber(t:GetSetting("timelineResolutionWidth"))==1080 and tonumber(t:GetSetting("timelineResolutionHeight"))==1920)
local pos=t:GetStartFrame()
for i,item in ipairs(shots) do
  local path=assert(item:GetMediaPoolItem()):GetClipProperty("File Path")
  assert(path:gsub("\\","/"):lower()==cfg.vertical[i]:lower(),"Verificar ligação do PNG "..i)
  assert(item:GetStart()==pos and item:GetDuration()==cfg.frames[i],"Duração inesperada no plano "..i)
  pos=pos+cfg.frames[i]
end
local song="sem música"
if #cfg.audio>0 then
  if t:GetTrackCount("audio")==0 then assert(t:AddTrack("audio","stereo")) end
  local first
  for _,v in ipairs(music:GetClipList()) do
    if v:GetName()=="01_musica.wav" then first=v end
  end
  assert(first)
  local fps=tonumber(first:GetClipProperty("FPS")) or tonumber(p:GetSetting("timelineFrameRate"))
  local r=m:AppendToTimeline({{mediaPoolItem=first,mediaType=2,trackIndex=1,recordFrame=t:GetStartFrame(),startFrame=0,endFrame=math.ceil(30*fps-0.00001)}})
  assert(r and r[1] and r[1]:GetMediaPoolItem() and r[1]:GetDuration()==900,"Verificar a duração em A1")
  song=r[1]:GetName()
end
assert(t:GetEndFrame()-t:GetStartFrame()==900)
return {timeline=t:GetName(),png=#shots,audio=song,frames=900,saved=resolve:GetProjectManager():SaveProject()}
