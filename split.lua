-- split.lua
-- Вставляет <!-- CHAPTER:NN|slug --> перед каждым H1.

local counter = 0

local function slugify(s)
  s = pandoc.text.lower(pandoc.utils.stringify(s))
  s = s:gsub("%s+", "-")
  s = s:gsub("[^%w%-_А-Яа-яЁё0-9]+", "")
  s = s:gsub("^%-+", ""):gsub("%-+$", "")
  return s
end

function Header(el)
  if el.level == 1 then
    counter = counter + 1
    local slug = slugify(el.content)
    local marker = "<!-- CHAPTER:" .. string.format("%02d", counter) .. "|" .. slug .. " -->"
    return { pandoc.RawBlock("markdown", marker), el }
  end
  return el
end

