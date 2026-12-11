-- probe_lyrics.lua - what Resolve reports for the audio clips of a timeline: source file, position, offset.
-- Changes nothing in the project.
-- Place: %APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Edit\
-- Start: Workspace -> Scripts -> probe_lyrics. Output: Workspace -> Console (Lua) and %TEMP%\wx_probe_lyrics.txt
--
-- Results with Resolve Studio 21.2.1.7 on Windows, 29.97 fps, timeline start 1080000, song of 8043 frames:
--   clip           GetStart GetDuration GetLeftOffset SourceStartFrame SourceEndFrame SourceStartTime SourceEndTime
--   unchanged      1080000  8043        0             0                8043           0               268.3681
--   10 s trimmed   1089303  7740        303           303              8043           10.1101         268.3681
--   split, part 1  1098000  1800        0             0                1800           0               60.06
--   split, part 2  1100118  6243        1800          1800             8043           60.06           268.3681
--   speed 110 %    1107000  7312        0             0                8043           0               268.3714366667
--   GetProperty has no speed key. GetClipProperty("File Path") returns the path with Ü and ç intact.

local resolve = Resolve()
local pm = resolve:GetProjectManager()
local project = pm and pm:GetCurrentProject()
local tl = project and project:GetCurrentTimeline()
if not tl then
  print("No timeline open.")
  return
end

local lines = {}
local function out(...)
  local parts = {}
  for i = 1, select("#", ...) do
    parts[#parts + 1] = tostring((select(i, ...)))
  end
  local s = table.concat(parts, " ")
  print(s)
  lines[#lines + 1] = s
end

local function show(v, depth)
  depth = depth or 0
  if type(v) ~= "table" then
    return tostring(v)
  end
  if depth > 2 then
    return "{...}"
  end
  local keys = {}
  for k in pairs(v) do
    keys[#keys + 1] = k
  end
  table.sort(keys, function(x, y) return tostring(x) < tostring(y) end)
  local parts = {}
  for _, k in ipairs(keys) do
    parts[#parts + 1] = tostring(k) .. "=" .. show(v[k], depth + 1)
  end
  return "{" .. table.concat(parts, ", ") .. "}"
end

-- "n/a" = method missing in this Resolve version
local function call(obj, method, ...)
  local okf, fn = pcall(function() return obj[method] end)
  if not okf or type(fn) ~= "function" then
    return "n/a"
  end
  local ok, a = pcall(fn, obj, ...)
  if not ok then
    return "error: " .. tostring(a)
  end
  return a
end

local function secs(frames, fps)
  local n = tonumber(frames)
  return n and string.format("%.3f s", n / fps) or "-"
end

local ITEM_CALLS = { "GetStart", "GetEnd", "GetDuration", "GetLeftOffset", "GetRightOffset",
                     "GetSourceStartFrame", "GetSourceEndFrame", "GetSourceStartTime", "GetSourceEndTime",
                     "GetClipEnabled" }
local CLIP_KEYS = { "File Path", "Type", "FPS", "Frames", "Duration", "Start", "End", "Start TC", "End TC",
                    "In", "Out", "Sample Rate", "Audio Ch" }

local start, last = tl:GetStartFrame(), tl:GetEndFrame()
local fps = tonumber(tl:GetSetting("timelineFrameRate")) or 25
out("-------- probe_lyrics | Resolve", resolve:GetVersionString(), resolve:GetProductName())
out("Timeline", tl:GetName(), "| start", start, tl:GetStartTimecode(), "| end", last,
    "| fps", tl:GetSetting("timelineFrameRate"), "| drop", tl:GetSetting("timelineDropFrameTimecode"))
out("GetMarkInOut", show(call(tl, "GetMarkInOut")), "| playhead", show(call(tl, "GetCurrentTimecode")))

local full_shown = false
local ok, err = pcall(function()
  local n = tonumber(tl:GetTrackCount("audio")) or 0
  out("Audio tracks:", n)
  for t = 1, n do
    local items = tl:GetItemListInTrack("audio", t) or {}
    out(string.format("=== A%d '%s' | %s | enabled %s | %d clips", t, show(call(tl, "GetTrackName", "audio", t)),
        show(call(tl, "GetTrackSubType", "audio", t)), show(call(tl, "GetIsTrackEnabled", "audio", t)), #items))
    for i, item in ipairs(items) do
      out(string.format("--- A%d clip %d: %s", t, i, show(call(item, "GetName"))))
      local v = {}
      for _, m in ipairs(ITEM_CALLS) do
        v[m] = call(item, m)
        out("  " .. m, show(v[m]))
      end
      out("  -> on the timeline from", secs((tonumber(v.GetStart) or 0) - start, fps),
          "| left offset", secs(v.GetLeftOffset, fps), "| source start frame", secs(v.GetSourceStartFrame, fps))
      out("  GetProperty", show(call(item, "GetProperty")))
      local mpi = call(item, "GetMediaPoolItem")
      if type(mpi) ~= "userdata" and type(mpi) ~= "table" then
        out("  GetMediaPoolItem", show(mpi))
      else
        local props = call(mpi, "GetClipProperty")
        if type(props) == "table" then
          for _, k in ipairs(CLIP_KEYS) do
            out("  Clip " .. k, show(props[k]))
          end
          local path = tostring(props["File Path"] or "")
          out("  Path ASCII only:", not path:find("[\128-\255]"))
          if not full_shown then
            out("  GetClipProperty (all keys):", show(props))
            full_shown = true
          end
        else
          out("  GetClipProperty", show(props))
        end
      end
    end
  end
end)
if not ok then
  out("Stopped with an error:", err)
end

-- io.open in Resolve's Lua takes ASCII paths only
local path = (os.getenv("TEMP") or "C:\\Temp") .. "\\wx_probe_lyrics.txt"
local f = io.open(path, "w")
if f then
  f:write(table.concat(lines, "\n"), "\n")
  f:close()
  print("Saved: " .. path)
else
  print("Not saved (path with non-ASCII characters?): " .. path)
end
