import json
import os
from collections import defaultdict
from typing import Dict, Tuple

from django.conf import settings

try:
    from openai import OpenAI  # type: ignore
except Exception:  # pragma: no cover
    OpenAI = None  # type: ignore


def generate_readme(symbols: Dict) -> Tuple[str, Dict]:
    """
    Generate a comprehensive README from repository analysis.
    Uses actual file contents to create meaningful documentation.
    Falls back to a detailed templated README if OpenAI is not available.
    Returns (markdown, summary_json).
    """
    api_key = getattr(settings, "OPENAI_API_KEY", "")
    if not api_key or OpenAI is None:
        return _generate_detailed_readme(symbols)

    try:
        # Prepare comprehensive context from file contents
        context = _prepare_context_for_llm(symbols)
        
        client = OpenAI(api_key=api_key)
        prompt = (
            "You are an expert technical writer. Analyze the following repository and create a comprehensive README.md file.\n\n"
            "The repository includes actual file contents and code structure. Create a detailed README with:\n"
            "1. **Project Overview** - What this project does based on the code analysis\n"
            "2. **Key Features** - Main features identified from the codebase\n"
            "3. **Project Structure** - Organization of files and directories\n"
            "4. **Technologies Used** - Programming languages and frameworks detected\n"
            "5. **Installation** - How to set up the project (based on package.json, requirements.txt, etc.)\n"
            "6. **Usage** - How to use the project based on main entry points found\n"
            "7. **Key Components** - Important modules, classes, and functions\n"
            "8. **Configuration** - Any configuration files or settings found\n"
            "\n"
            "Be specific and reference actual code when possible. Use proper Markdown formatting.\n\n"
            f"Repository Analysis:\n{context}"
        )
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You write clear, comprehensive, and helpful technical documentation based on code analysis."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=4000,
        )
        md = response.choices[0].message.content or ""
        return md, {"symbols": symbols, "generated_with_ai": True}
    except Exception:
        # Fallback to detailed README if OpenAI fails
        return _generate_detailed_readme(symbols)


def _prepare_context_for_llm(symbols: Dict) -> str:
    """Prepare a comprehensive context string from repository analysis."""
    modules = symbols.get("modules", [])
    if not modules:
        return "No files found in repository."
    
    # Organize by language and type
    by_language = defaultdict(list)
    config_files = []
    readme_files = []
    main_files = []
    test_files = []
    
    total_files = len(modules)
    total_size = sum(m.get("size", 0) for m in modules)
    
    # Sample key files for context (limit to avoid token limits)
    key_files_sample = []
    max_files_for_context = 30  # Limit number of files to include
    
    for module in modules:
        path = module.get("path", "")
        language = module.get("language", "text")
        content = module.get("content", "")
        
        by_language[language].append(path)
        
        # Categorize files
        path_lower = path.lower()
        if any(x in path_lower for x in ["readme", "read_me", "read-me"]):
            readme_files.append(path)
        elif any(x in path_lower for x in ["config", "settings", ".env", "setup.py", "package.json", "requirements.txt", "pyproject.toml"]):
            config_files.append(path)
        elif any(x in path_lower for x in ["main", "app", "index", "__main__", "entry"]):
            main_files.append(path)
        elif any(x in path_lower for x in ["test", "spec", "__tests__"]):
            test_files.append(path)
        
        # Include important files in context
        if len(key_files_sample) < max_files_for_context:
            # Prioritize main files, config files, and files with many functions/classes
            priority = 0
            if path in main_files or path in config_files:
                priority = 2
            elif len(module.get("functions", [])) > 0 or len(module.get("classes", [])) > 0:
                priority = 1
            
            if priority > 0 or len(key_files_sample) < 10:
                # Truncate very long files
                content_preview = content[:5000] if len(content) > 5000 else content
                if len(content) > 5000:
                    content_preview += "\n\n[Content truncated...]"
                
                key_files_sample.append({
                    "path": path,
                    "language": language,
                    "size": module.get("size", 0),
                    "functions": len(module.get("functions", [])),
                    "classes": len(module.get("classes", [])),
                    "content": content_preview,
                    "priority": priority
                })
    
    # Sort by priority
    key_files_sample.sort(key=lambda x: (-x["priority"], -x["functions"] - x["classes"]))
    
    # Build context string
    context_parts = [
        f"Repository Statistics:",
        f"- Total files analyzed: {total_files}",
        f"- Total size: {total_size / 1024:.1f} KB",
        f"- Languages detected: {', '.join(sorted(by_language.keys()))}",
        "",
        f"File Distribution by Language:",
    ]
    
    for lang, files in sorted(by_language.items()):
        context_parts.append(f"- {lang}: {len(files)} files")
    
    if main_files:
        context_parts.append(f"\nMain Entry Points: {', '.join(main_files[:5])}")
    if config_files:
        context_parts.append(f"\nConfiguration Files: {', '.join(config_files[:5])}")
    if test_files:
        context_parts.append(f"\nTest Files: {', '.join(test_files[:5])}")
    
    context_parts.append("\n\nKey Files Content:\n" + "="*80 + "\n")
    
    for file_info in key_files_sample[:max_files_for_context]:
        context_parts.append(f"\n{'='*80}")
        context_parts.append(f"FILE: {file_info['path']}")
        context_parts.append(f"Language: {file_info['language']} | Size: {file_info['size']} bytes")
        context_parts.append(f"Functions: {file_info['functions']} | Classes: {file_info['classes']}")
        context_parts.append(f"{'='*80}")
        context_parts.append(file_info['content'])
        context_parts.append("")
    
    return "\n".join(context_parts)


def _generate_detailed_readme(symbols: Dict) -> Tuple[str, Dict]:
    """Generate a detailed README from repository analysis without AI."""
    modules = symbols.get("modules", [])
    if not modules:
        return "# AutoDoc Generated README\n\nNo files found in repository.", {"symbols": symbols}
    
    # Organize data
    by_language = defaultdict(list)
    config_files = []
    readme_files = []
    main_files = []
    test_files = []
    all_functions = []
    all_classes = []
    
    for module in modules:
        path = module.get("path", "")
        language = module.get("language", "text")
        by_language[language].append(path)
        
        path_lower = path.lower()
        if "readme" in path_lower:
            readme_files.append(path)
        elif any(x in path_lower for x in ["config", "settings", ".env", "setup.py", "package.json", "requirements.txt", "pyproject.toml"]):
            config_files.append(path)
        elif any(x in path_lower for x in ["main", "app", "index", "__main__", "entry"]):
            main_files.append(path)
        elif any(x in path_lower for x in ["test", "spec", "__tests__"]):
            test_files.append(path)
        
        # Collect functions and classes
        for func in module.get("functions", []):
            all_functions.append({
                "name": func.get("name", ""),
                "file": path,
                "doc": func.get("doc", ""),
                "args": func.get("args", [])
            })
        
        for cls in module.get("classes", []):
            all_classes.append({
                "name": cls.get("name", ""),
                "file": path,
                "doc": cls.get("doc", ""),
                "methods": len(cls.get("methods", []))
            })
    
    # Build README
    lines = [
        "# Repository Documentation",
        "",
        "## Overview",
        "This repository has been automatically analyzed to generate documentation.",
        f"Total files analyzed: **{len(modules)}**",
        "",
        "## Technologies Used",
    ]
    
    for lang, files in sorted(by_language.items()):
        lines.append(f"- **{lang.capitalize()}**: {len(files)} files")
    
    lines.extend([
        "",
        "## Project Structure",
        "",
        "### Key Directories and Files",
    ])
    
    # Show directory structure
    dirs = defaultdict(set)
    for module in modules[:50]:  # Limit to first 50 files
        path = module.get("path", "")
        parts = path.split("/")
        if len(parts) > 1:
            dirs[parts[0]].add("/".join(parts[1:]))
        else:
            dirs["root"].add(path)
    
    for dir_name in sorted(dirs.keys())[:20]:
        if dir_name == "root":
            for file in sorted(list(dirs[dir_name]))[:10]:
                lines.append(f"- `{file}`")
        else:
            lines.append(f"- `{dir_name}/` ({len(dirs[dir_name])} files)")
    
    if main_files:
        lines.extend([
            "",
            "## Entry Points",
        ])
        for main_file in main_files[:5]:
            lines.append(f"- `{main_file}`")
    
    if config_files:
        lines.extend([
            "",
            "## Configuration Files",
        ])
        for config_file in config_files[:10]:
            lines.append(f"- `{config_file}`")
    
    if all_classes:
        lines.extend([
            "",
            "## Key Classes",
        ])
        for cls in all_classes[:20]:
            doc = f" - {cls['doc']}" if cls['doc'] else ""
            lines.append(f"- **{cls['name']}** in `{cls['file']}` ({cls['methods']} methods){doc}")
    
    if all_functions:
        lines.extend([
            "",
            "## Key Functions",
        ])
        for func in all_functions[:30]:
            args_str = ", ".join(func['args']) if func['args'] else "()"
            doc = f" - {func['doc']}" if func['doc'] else ""
            lines.append(f"- **{func['name']}({args_str})** in `{func['file']}`{doc}")
    
    lines.extend([
        "",
        "## Installation",
        "",
        "### Prerequisites",
        "- Python 3.x (if Python project)",
        "- Node.js (if JavaScript/TypeScript project)",
        "",
        "### Setup",
        "1. Clone the repository",
        "2. Install dependencies:",
        "   - For Python: `pip install -r requirements.txt`",
        "   - For Node.js: `npm install`",
        "3. Configure environment variables if needed",
        "",
        "## Usage",
        "",
        "Run the main application:",
        "- Check main entry points listed above",
        "- Follow project-specific documentation",
        "",
        "## Testing",
    ])
    
    if test_files:
        lines.append(f"Test files found: {len(test_files)}")
        for test_file in test_files[:5]:
            lines.append(f"- `{test_file}`")
    else:
        lines.append("No dedicated test files detected.")
    
    lines.extend([
        "",
        "## Notes",
        "- This documentation was automatically generated",
        "- Some files may be truncated if they exceed size limits",
        "- For detailed usage, refer to the original repository documentation",
    ])
    
    summary = {
        "symbols": symbols,
        "stats": {
            "total_files": len(modules),
            "languages": dict(by_language),
            "total_functions": len(all_functions),
            "total_classes": len(all_classes),
        }
    }
    
    return "\n".join(lines), summary





