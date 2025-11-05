import ast
import os
from pathlib import Path
from typing import Dict, List, Set


# Common ignore patterns
IGNORE_DIRS: Set[str] = {
    ".git", ".svn", ".hg", "__pycache__", "node_modules", "venv", "env", 
    ".venv", ".env", "dist", "build", ".next", ".cache", "target", 
    ".idea", ".vscode", "coverage", ".pytest_cache", ".mypy_cache",
    "vendor", "lib", "libs", "bin", "obj", ".nuget"
}

IGNORE_FILES: Set[str] = {
    ".gitignore", ".gitattributes", ".DS_Store", "Thumbs.db", ".env",
    "package-lock.json", "yarn.lock", "poetry.lock", "Pipfile.lock"
}

# Maximum file size to read (500KB)
MAX_FILE_SIZE = 500 * 1024

# Supported file extensions
CODE_EXTENSIONS = {".py", ".js", ".jsx", ".ts", ".tsx", ".md", ".txt", 
                   ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg",
                   ".html", ".css", ".scss", ".sass", ".sh", ".bat",
                   ".go", ".rs", ".java", ".cpp", ".c", ".h", ".hpp",
                   ".rb", ".php", ".swift", ".kt", ".dart", ".r", ".sql"}


def _should_ignore(path: Path, repo_path: str) -> bool:
    """Check if a file or directory should be ignored."""
    try:
        rel_path = path.relative_to(repo_path)
        parts = rel_path.parts
    except ValueError:
        # Path is outside repo, skip it
        return True
    
    # Check if any part of the path is in ignore dirs
    for part in parts:
        if part in IGNORE_DIRS:
            return True
        # Ignore hidden directories (but allow .github, .vscode if they're important)
        if part.startswith(".") and part not in {".github", ".vscode"} and len(part) > 1:
            return True
    
    # Check if file is in ignore list
    if path.name in IGNORE_FILES:
        return True
    
    return False


def extract_symbols(repo_path: str) -> Dict[str, List[dict]]:
    """
    Extract symbols and file contents from repository.
    Returns a dictionary with modules containing:
    - path: relative file path
    - language: detected language
    - content: file content (truncated if too large)
    - size: file size in bytes
    - functions: list of functions
    - classes: list of classes
    """
    results = {"modules": []}
    
    for root, dirs, files in os.walk(repo_path):
        # Filter out ignored directories
        dirs[:] = [
            d for d in dirs 
            if d not in IGNORE_DIRS 
            and not (d.startswith(".") and d not in {".github", ".vscode"} and len(d) > 1)
        ]
        
        for name in files:
            file_path = Path(root) / name
            
            # Skip ignored files
            if _should_ignore(file_path, repo_path):
                continue
            
            # Check if file extension is supported
            if file_path.suffix.lower() not in CODE_EXTENSIONS:
                continue
            
            # Check file size
            try:
                file_size = file_path.stat().st_size
                if file_size > MAX_FILE_SIZE:
                    # Skip very large files but note them
                    results["modules"].append({
                        "path": str(file_path.relative_to(repo_path)),
                        "language": _detect_language(str(file_path)),
                        "content": f"[File too large: {file_size} bytes, skipped]",
                        "size": file_size,
                        "functions": [],
                        "classes": [],
                        "truncated": True
                    })
                    continue
            except Exception:
                continue
            
            # Read file content
            try:
                source = file_path.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            
            # Detect language
            is_py = file_path.suffix.lower() == ".py"
            is_js = file_path.suffix.lower() in {".js", ".jsx", ".ts", ".tsx"}
            language = _detect_language(str(file_path))
            
            module_info = {
                "path": str(file_path.relative_to(repo_path)),
                "language": language,
                "content": source,
                "size": file_size,
                "functions": [],
                "classes": [],
                "truncated": False
            }
            
            # Extract symbols for Python files
            if is_py:
                try:
                    tree = ast.parse(source)
                    for node in ast.iter_child_nodes(tree):
                        if isinstance(node, ast.FunctionDef):
                            module_info["functions"].append({
                                "name": node.name,
                                "doc": ast.get_docstring(node) or "",
                                "args": [a.arg for a in node.args.args],
                                "line": node.lineno
                            })
                        elif isinstance(node, ast.ClassDef):
                            class_info = {
                                "name": node.name,
                                "doc": ast.get_docstring(node) or "",
                                "methods": [],
                                "line": node.lineno
                            }
                            for item in node.body:
                                if isinstance(item, ast.FunctionDef):
                                    class_info["methods"].append({
                                        "name": item.name,
                                        "doc": ast.get_docstring(item) or "",
                                        "args": [a.arg for a in item.args.args],
                                        "line": item.lineno
                                    })
                            module_info["classes"].append(class_info)
                except Exception:
                    pass  # Continue even if AST parsing fails
            
            # Extract symbols for JS/TS files (basic pattern matching)
            elif is_js:
                for line_num, line in enumerate(source.splitlines(), 1):
                    line_stripped = line.strip()
                    # Match function declarations
                    if line_stripped.startswith("function ") or "function " in line_stripped and "(" in line_stripped:
                        parts = line_stripped.split("function", 1)
                        if len(parts) > 1:
                            func_part = parts[1].strip().split("(")[0].strip()
                            if func_part:
                                module_info["functions"].append({
                                    "name": func_part,
                                    "doc": "",
                                    "args": [],
                                    "line": line_num
                                })
                    # Match class declarations
                    elif line_stripped.startswith("class ") or "class " in line_stripped:
                        parts = line_stripped.split("class", 1)
                        if len(parts) > 1:
                            class_part = parts[1].strip().split("{")[0].strip().split(" ")[0]
                            if class_part:
                                module_info["classes"].append({
                                    "name": class_part,
                                    "doc": "",
                                    "methods": [],
                                    "line": line_num
                                })
            
            results["modules"].append(module_info)
    
    return results


def _detect_language(path: str) -> str:
    """Detect programming language from file extension."""
    ext = Path(path).suffix.lower()
    lang_map = {
        ".py": "python",
        ".js": "javascript",
        ".jsx": "javascript",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".md": "markdown",
        ".json": "json",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".toml": "toml",
        ".html": "html",
        ".css": "css",
        ".scss": "scss",
        ".sass": "sass",
        ".sh": "bash",
        ".bat": "batch",
        ".go": "go",
        ".rs": "rust",
        ".java": "java",
        ".cpp": "cpp",
        ".c": "c",
        ".h": "c",
        ".hpp": "cpp",
        ".rb": "ruby",
        ".php": "php",
        ".swift": "swift",
        ".kt": "kotlin",
        ".dart": "dart",
        ".r": "r",
        ".sql": "sql",
        ".txt": "text",
        ".ini": "ini",
        ".cfg": "config"
    }
    return lang_map.get(ext, "text")


