-- autohdr.lua
-- Превращает абзацы вида "1 Раздел", "2.1 Подраздел", "3.1.1 ..." в Header 1/2/3/4.
-- H1: "N Текст" (без точки в числе); H2+: "N.N Текст" (кол-во точек +1 = уровень).

local function inlines_from_text(t)
  return { pandoc.Str(t) }
end

function Para(el)
  local s = pandoc.utils.stringify(el)

  -- H1: "1 Название главы" -> "# Название главы" (номер в тексте H1 удаляем)
  local n1, rest1 = s:match("^(%d+)%s+(.+)$")
  if n1 and not rest1:match("^%d+%.") then
    return pandoc.Header(1, inlines_from_text(rest1))
  end

  -- H2: "1.1 Название"
  local n2, rest2 = s:match("^((%d+%.%d+))%s+(.+)$")
  if n2 then
    return pandoc.Header(2, inlines_from_text(n2 .. " " .. rest2))
  end

  -- H3: "1.1.1 Название"
  local n3, rest3 = s:match("^((%d+%.%d+%.%d+))%s+(.+)$")
  if n3 then
    return pandoc.Header(3, inlines_from_text(n3 .. " " .. rest3))
  end

  -- H4: "1.1.1.1 Название"
  local n4, rest4 = s:match("^((%d+%.%d+%.%d+%.%d+))%s+(.+)$")
  if n4 then
    return pandoc.Header(4, inlines_from_text(n4 .. " " .. rest4))
  end

  return el
end

