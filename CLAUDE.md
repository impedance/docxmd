# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a DOCX to Markdown conversion system for Russian technical documentation. The system converts DOCX files into structured, multi-chapter Markdown files with proper formatting, image handling, and YAML frontmatter.

## Architecture

The conversion pipeline consists of four main components:

1. **Pandoc conversion** - Converts DOCX to initial Markdown
2. **Lua filters** - Process document structure and formatting
3. **Python post-processing** - Handles advanced formatting and file organization  
4. **Output generation** - Creates final chapter files with proper structure

### Key Files

- `input.docx` - Source DOCX document to convert
- `rules.lua` - Header normalization (converts first header to H1, removes numbering)
- `autohdr.lua` - Converts numbered paragraphs to proper headers (H1-H4)
- `split.lua` - Inserts chapter markers for document splitting
- `postprocess.py` - Main post-processing script for formatting and organization
- `formatting_rules.md` - Comprehensive formatting specification (Russian)

### Processing Pipeline

1. Pandoc converts DOCX → Markdown using Lua filters
2. Document is processed through filters in sequence:
   - `autohdr.lua` - Detects and converts numbered headings
   - `rules.lua` - Normalizes header levels
   - `split.lua` - Adds chapter break markers
3. `postprocess.py` splits into chapters and applies formatting rules
4. Output is generated in `out/chapters/` with proper structure

## Common Commands

### Running the Conversion

The system uses Pandoc with Lua filters followed by Python post-processing:

```bash
# Full conversion pipeline (typical usage)
pandoc input.docx --lua-filter=autohdr.lua --lua-filter=rules.lua --lua-filter=split.lua -t markdown -o out/_all.md --extract-media=out/images

# Post-process and split into chapters
python3 postprocess.py out/_all.md out/chapters out/images "/images/developer/administrator"
```

### Development Commands

```bash
# Activate virtual environment
source .venv/bin/activate

# Test Python syntax
python3 -m py_compile postprocess.py

# Check Pandoc version
pandoc --version

# Preview generated chapters
ls out/chapters/
head out/chapters/*.md
```

## Output Structure

- `out/_all.md` - Complete converted document
- `out/chapters/` - Individual chapter files with YAML frontmatter
- `out/images/` - Extracted and organized images with proper directory structure

## Formatting Rules Implementation

The system implements complex Russian technical documentation formatting:

- **Headers**: H1 without numbers, H2-H4 with X.Y numbering preserved
- **Special blocks**: `::AppAnnotation::` for important information
- **Lists**: Automatic punctuation (semicolons, final periods)
- **Images**: Converted to `::sign-image::` blocks with proper paths
- **Code blocks**: Terminal commands auto-detected and wrapped in \`\`\`bash
- **Tables**: Support for complex HTML tables when needed

## Known Issues

Based on `todos.txt`, current issues include:

- Text splitting problems (content ending up in last chapter only)
- Need for comprehensive formatting tests
- Filename generation should use English slugs
- Image path organization needs refinement

## File Encoding

All files use UTF-8 encoding. Generated chapter files include Cyrillic text and should maintain proper encoding throughout the pipeline.