# postprocess.py
import re, os, sys, shutil
from pathlib import Path

src_all   = Path(sys.argv[1])          # ./out/_all.md
chapters  = Path(sys.argv[2])          # ./out/chapters
media_src = Path(sys.argv[3])          # ./out/images (куда pandoc вытащил картинки)
img_root  = sys.argv[4].rstrip("/")    # "/images/developer/administrator"  (логический root в ссылках)

chapters.mkdir(parents=True, exist_ok=True)

text = src_all.read_text(encoding="utf-8")

# ==== 1) Разбивка по маркерам CHAPTER ====
pat = re.compile(r"<!-- CHAPTER:(\d{2})\|([^\s>]+) -->")
matches = list(pat.finditer(text))
slices = []
if matches:
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i+1].start() if i+1 < len(matches) else len(text)
        num = m.group(1)
        slug = m.group(2)
        chunk = text[start:end]
        slices.append((num, slug, chunk))
else:
    # если нет H1: один файл
    slices.append(("00", "untitled", text))

# ==== 2) Вспомогалки ====
def first_h1_or_fallback(md):
    for line in md.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    for line in md.splitlines():
        if line.strip():
            return line.strip()
    return "Без названия"

def ensure_h1(md, title):
    body = md.lstrip()
    if not body.startswith("# "):
        return f"# {title}\n\n{md.strip()}\n"
    return md

def app_annotation(md):
    # первый длинный абзац (>=2 предложений) превратим в ::AppAnnotation
    out, used = [], False
    paras = md.split("\n\n")
    for p in paras:
        if (not used) and (p.strip() and not p.strip().startswith("#")):
            sentences = re.split(r"[.!?]\s+", p.strip())
            if len([s for s in sentences if s]) >= 2 and len(p) > 180:
                out.append("::AppAnnotation\n" + p.strip() + "\n::")
                used = True
                continue
        out.append(p)
    return "\n\n".join(out)

def punctuate_lists(md):
    lines, out = md.splitlines(), []
    i = 0
    while i < len(lines):
        if lines[i].startswith("- "):
            block = []
            while i < len(lines) and (lines[i].startswith("- ") or lines[i].startswith("  ") or lines[i].strip()==""):
                block.append(lines[i]); i += 1
            item_idx = [k for k,l in enumerate(block) if l.startswith("- ")]
            for j, idx in enumerate(item_idx):
                s = block[idx]
                if re.search(r"`[^`]*`", s) or re.search(r"\]\([^)]+\)", s):  # не трогаем, если есть код/ссылки
                    block[idx] = s
                else:
                    t = re.sub(r"[.;:]+\s*$","",s.rstrip())
                    end = "." if j == len(item_idx)-1 else ";"
                    block[idx] = t + end
            out.extend(block)
        else:
            out.append(lines[i]); i += 1
    return "\n".join(out)

def group_term_blocks(md):
    # объединяем подряд идущие "терминальные" строки в один fenced code
    # эвристика: строки начинаются с команды
    cmd = re.compile(r"^\s*(sudo|docker|systemctl|psql|createdb|git|kubectl|helm|wget|curl|echo|apt|dnf|yum|tuned-adm|sysctl)\b")
    lines, out = md.splitlines(), []
    i = 0
    while i < len(lines):
        if cmd.match(lines[i]):
            block = []
            while i < len(lines) and (cmd.match(lines[i]) or lines[i].strip()=="" or lines[i].startswith("# ")==False and lines[i].startswith("```")==False):
                if lines[i].startswith("# "): break
                block.append(lines[i]); i += 1
            # обрежем пустые в начале/конце
            while block and block[0].strip()=="":
                block.pop(0)
            while block and block[-1].strip()=="":
                block.pop()
            if block:
                out.append("```bash")
                out.extend(block)
                out.append("```")
            continue
        out.append(lines[i]); i += 1
    return "\n".join(out)

def replace_images_with_sign(md, chapter_slug, phys_dest_root):
    # ищем ![alt](path)  -> ::sign-image блоки, с нумерацией в пределах главы
    img_re = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
    counter = 0
    acc, last_end = [], 0
    phys_dest_root = Path(phys_dest_root)  # ./out/images/developer/administrator/<slug>/
    phys_dest_root.mkdir(parents=True, exist_ok=True)

    for m in img_re.finditer(md):
        acc.append(md[last_end:m.start()])
        alt = (m.group(1) or "").strip()
        url = m.group(2).strip()

        # абсолютные http/https не трогаем
        if re.match(r"^(https?:)?//", url, flags=re.I):
            acc.append(m.group(0))
            last_end = m.end()
            continue

        counter += 1
        new_name = f"picture_{counter}.png"
        # физически перенесём файл в нужную структуру
        src_path = (media_src / Path(url)).resolve() if not Path(url).is_absolute() else Path(url)
        dst_dir  = phys_dest_root / chapter_slug
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst_path = dst_dir / new_name
        try:
            if src_path.exists():
                shutil.copyfile(src_path, dst_path)
        except Exception:
            pass  # не падаем, если файл не найден; оставим как есть

        logical = f"{img_root}/{chapter_slug}/{new_name}"
        sign = alt if alt else f"Рисунок {counter} – {chapter_slug.replace('-', ' ').title()}"
        block = f"\n::sign-image\nsrc: {logical}\nsign: {sign}\n::\n"
        acc.append(block)
        last_end = m.end()

    acc.append(md[last_end:])
    return "".join(acc)

def fix_image_links_relative(md):
    # если где-то остались относительные ![](images/..), сделаем ../images/..
    def repl(m):
        alt, url = m.group(1), m.group(2)
        if re.match(r"^(https?:)?//", url, flags=re.I): return m.group(0)
        url = re.sub(r"^\./?", "", url)
        if not url.startswith("../"):
            url = "../" + url
        return f"![{alt}]({url})"
    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl, md)

# ==== 3) Обработка каждой главы ====
for num, slug, chunk in slices:
    title = first_h1_or_fallback(chunk)
    body  = ensure_h1(chunk.strip(), title)

    # 3.1 AppAnnotation (первый длинный абзац)
    body = app_annotation(body)

    # 3.2 Группировка терминальных команд в ```bash
    body = group_term_blocks(body)

    # 3.3 Картинки -> ::sign-image + перенос/переименование
    phys_root = media_src.parent / Path(img_root.strip("/"))  # ./out/images/developer/administrator
    body = replace_images_with_sign(body, slug, phys_root)

    # 3.4 Подчистить списки (; и .)
    body = punctuate_lists(body)

    # 3.5 (опционально) относительные ссылки на оставшиеся картинки
    body = fix_image_links_relative(body)

    # Frontmatter + контент
    fm = f"---\ntitle: {title}\n---\n\n"
    out_path = chapters / f"{num}-{slug}.md"
    out_path.write_text(fm + body.strip() + "\n", encoding="utf-8")

