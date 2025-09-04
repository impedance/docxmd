-- rules.lua
-- 1) Гарантирует, что самый верхний заголовок станет H1.
-- 2) Удаляет ведущую нумерацию у H1 (держим H1 без числа).
-- 3) Остальные уровни не трогаем (H2+ уже содержат X.Y... как в исходнике).

local first_header_level = nil
local offset = 0

function Header(el)
  if not first_header_level then
    first_header_level = el.level
    if first_header_level > 1 then
      offset = first_header_level - 1
    end
  end

  if offset > 0 then
    el.level = math.max(1, el.level - offset)
  end

  if el.level == 1 then
    local txt = pandoc.utils.stringify(el.content)
    local stripped = txt:gsub("^%d+%s+", "")  -- убираем "1 " в начале
    el.content = { pandoc.Str(stripped) }
  end

  return el
end

