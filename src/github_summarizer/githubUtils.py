
from typing import Optional
import re
import base64
import httpx
from dataclasses import dataclass


GITHUB_API = "https://api.github.com"
_HEADERS = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}



SKIP_DIRS = {
    # Node / JS / TS
    "node_modules", ".pnpm-store", ".yarn", ".yarn-cache", ".parcel-cache",
    ".next", ".nuxt", ".svelte-kit", ".turbo", ".vercel", ".expo",
    "dist", "build", "out", "coverage", ".nyc_output",

    # Python
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".tox", ".nox", ".hypothesis", ".ipynb_checkpoints",
    "venv", ".venv", "env", ".env",
    "eggs", ".eggs", "*.egg-info", "pip-wheel-metadata",
    "htmlcov",

    # Java / JVM (Maven / Gradle / Kotlin / Scala)
    "target", ".gradle", "buildSrc", ".mvn",
    ".idea",  # also IDE but very common in JVM projects
    "out",

    # .NET / C#
    "bin", "obj", ".vs",

    # Go
    "vendor",  # if vendored deps
    ".coverprofile",

    # Rust
    "target",  # rust build output

    # C / C++ / CMake
    "cmake-build-debug", "cmake-build-release",
    "CMakeFiles", "CMakeCache.txt",
    "Debug", "Release", "x64", "x86",

    # Swift / iOS / macOS
    "DerivedData", ".build", "Pods",
    "xcuserdata",

    # Android
    ".cxx", ".externalNativeBuild",
    "captures",

    # PHP / Composer
    "vendor",

    # Ruby
    ".bundle", "log", "tmp",

    # Terraform / IaC
    ".terraform", ".terragrunt-cache",
    ".serverless", ".chalice",

    # Docker
    ".docker",

    # Git
    ".git", ".github", ".gitlab",

    # CI / misc caches
    ".cache", ".sass-cache",
    ".eslintcache",
    ".angular",

    # IDEs / Editors
    ".idea", ".vscode", ".fleet",
    ".settings", ".project", ".classpath",
    ".history",

    # Testing / reports
    "test-results", "reports",

    # Monorepo tools
    ".nx", ".rush", ".lerna",

    # Package managers
    ".pnpm", ".yarn-integrity",

    # Misc
    "third_party",
}



SKIP_FILENAMES = {
    # --- Lock files (dependency resolution) ---
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "bun.lockb",
    "poetry.lock",
    "Pipfile.lock",
    "requirements.lock",
    "uv.lock",
    "Cargo.lock",
    "composer.lock",
    "Gemfile.lock",
    "mix.lock",              # Elixir
    "Podfile.lock",          # iOS / CocoaPods
    "packages.lock.json",    # .NET
    "go.sum",                # Go modules

    # --- Minified / bundled frontend artifacts ---
    "*.min.js",
    "*.min.css",
    "*.bundle.js",
    "*.chunk.js",
    "*.map",                 # source maps

    # --- Compiled / binary artifacts ---
    "*.pyc",
    "*.pyo",
    "*.pyd",
    "*.so",
    "*.dll",
    "*.dylib",
    "*.exe",
    "*.out",
    "*.o",
    "*.obj",
    "*.a",
    "*.lib",
    "*.class",
    "*.jar",
    "*.war",
    "*.ear",

    # --- Logs ---
    "*.log",
    "npm-debug.log",
    "yarn-error.log",

    # --- Coverage / reports ---
    ".coverage",
    "coverage.xml",
    "lcov.info",
    "clover.xml",
    "jacoco.xml",

    # --- Test caches ---
    ".pytest_cache",
    ".nox",
    ".tox",

    # --- OS metadata ---
    ".DS_Store",
    "Thumbs.db",
    "desktop.ini",

    # --- Editor swap / temp files ---
    "*.swp",
    "*.swo",
    "*~",

    # --- Terraform ---
    "terraform.tfstate",
    "terraform.tfstate.backup",

    # --- Docker ---
    "docker-compose.override.yml",

    # --- Misc generated ---
    "tags",                  # ctags
    "compile_commands.json", # CMake tooling
}



SKIP_EXTENSIONS = {
    # --- Images ---
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp",
    ".bmp", ".tiff", ".tif", ".psd", ".ai",

    # --- Audio / Video ---
    ".mp3", ".wav", ".ogg", ".flac",
    ".mp4", ".mov", ".avi", ".mkv", ".webm",

    # --- Documents / Office ---
    ".pdf", ".doc", ".docx", ".xls", ".xlsx",
    ".ppt", ".pptx", ".rtf",

    # --- Archives / Compressed ---
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".lz",
    ".lzma", ".7z", ".rar", ".iso", ".img", ".dmg",

    # --- Package / Installer ---
    ".whl", ".egg", ".apk", ".ipa",
    ".msi", ".deb", ".rpm", ".nupkg",

    # --- Compiled / Binary ---
    ".exe", ".dll", ".dylib", ".so",
    ".o", ".obj", ".a", ".lib",
    ".out", ".elf", ".wasm",
    ".class", ".jar", ".war", ".ear", ".jmod",
    ".pyc", ".pyo", ".pyd",
    ".pdb",

    # --- Lock / Dependency ---
    ".lock", ".sum",

    # --- Databases ---
    ".sqlite", ".sqlite3", ".db", ".db3",

    # --- Scientific / Data ---
    ".parquet", ".feather",
    ".pkl", ".pickle", ".joblib",
    ".npy", ".npz",
    ".h5", ".hdf5",
    ".mat",

    # --- ML Models / Checkpoints ---
    ".pt", ".pth", ".ckpt", ".onnx",
    ".pb", ".tflite",

    # --- Coverage / Profiling ---
    ".coverage", ".gcda", ".gcno",
    ".prof",

    # --- Logs / Dumps ---
    ".log", ".trace", ".stackdump",

    # --- Fonts ---
    ".ttf", ".otf", ".woff", ".woff2", ".eot",

    # --- IDE / Tooling Metadata ---
    ".iml", ".ipr", ".iws",
}


# Tier 1 — highest priority: always fetch these first
TIER1_NAMES = {
    "readme.md", "readme.rst", "readme.txt", "readme",
    "pyproject.toml", "setup.py", "setup.cfg",
    "package.json", "cargo.toml", "go.mod", "pom.xml",
    "gemfile", "build.gradle", "cmake.txt",
    "dockerfile", "docker-compose.yml", "docker-compose.yaml",
    ".env.example", "makefile",
}

# Tier 2 — entry points and top-level source
TIER2_PATTERNS = [
    r"^src/[^/]+/__init__\.py$",
    r"^src/[^/]+/main\.py$",
    r"^[^/]+/__init__\.py$",
    r"^[^/]+/main\.py$",
    r"^main\.[a-z]+$",
    r"^app\.[a-z]+$",
    r"^index\.[a-z]+$",
    r"^server\.[a-z]+$",
    r"^__init__\.[a-z]+$",
]

SOURCE_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".go", ".rs", ".java", ".kt",
    ".rb", ".php", ".c", ".cpp", ".h", ".hpp", ".cs", ".swift", ".r",
    ".scala", ".clj", ".ex", ".exs", ".ml", ".hs", ".lua", ".sh",
    ".yaml", ".yml", ".toml", ".json", ".tf", ".hcl", ".sql",
    ".md", ".rst", ".txt",
}

@dataclass
class RepoFile:
    path: str
    content: str
    size: int


@dataclass
class RepoContext:
    name: str
    description: str
    primary_language: Optional[str]
    topics: list[str]
    stars: int
    forks: int
    license: Optional[str]
    default_branch: str
    tree: list[str]           # full filtered path list (for structure section)
    files: list[RepoFile]     # fetched file contents
    recent_commits: Optional[list[dict]] = None  # optional recent commits data



async def fetch_repo_context(
    url: str,
    max_context_chars: int = 80_000,
    github_token: Optional[str] = None,
) -> RepoContext:
    """
    Main entry point. Fetches metadata + selected file contents for a repo.
    """
    owner, repo = parse_owner_repo(url)
    headers = _make_headers(github_token)

    async with httpx.AsyncClient(headers=headers, timeout=20) as client:
        # 1. Metadata
        meta = await _fetch(client, f"{GITHUB_API}/repos/{owner}/{repo}")

        default_branch = meta.get("default_branch", "main")

        ctx = RepoContext(
            name=meta.get("full_name", f"{owner}/{repo}"),
            description=meta.get("description") or "",
            primary_language=meta.get("language"),
            topics=meta.get("topics", []),
            stars=meta.get("stargazers_count", 0),
            forks=meta.get("forks_count", 0),
            license=(meta.get("license") or {}).get("spdx_id"),
            default_branch=default_branch,
            tree=[],
            files=[],
        )

        # 2. Full file tree (flat, recursive)
        try:
            tree_data = await _fetch(
                client,
                f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/{default_branch}?recursive=1",
            )
            all_blobs = [
                item for item in tree_data.get("tree", [])
                if item.get("type") == "blob"
            ]
        except httpx.HTTPStatusError:
            all_blobs = []

        # 3. Filter and sort by tier
        candidates = []
        for blob in all_blobs:
            path = blob.get("path", "")
            if not _should_skip_path(path):
                candidates.append((path, blob.get("size", 0)))

        # Build the filtered tree (for structure description — all paths, no content)
        ctx.tree = [p for p, _ in candidates]

        # Sort: tier first, then by path depth (shallower = more important), then alpha
        candidates.sort(key=lambda x: (_tier(x[0]), x[0].count("/"), x[0]))

        # 4. Greedily fetch content within budget
        budget = max_context_chars
        fetched: list[RepoFile] = []

        for path, size in candidates:
            if size > 100_000:      # skip files > 100 KB individually
                continue
            if budget <= 0:
                break

            try:
                file_data = await _fetch(
                    client,
                    f"{GITHUB_API}/repos/{owner}/{repo}/contents/{path}",
                )
                if isinstance(file_data, list):
                    continue  # it's a directory listing, skip
                raw = file_data.get("content", "")
                if not raw:
                    continue
                content = base64.b64decode(raw).decode("utf-8", errors="replace")

                # Truncate individual files to 8 KB to spread budget across more files
                if len(content) > 8_000:
                    content = content[:8_000] + "\n... [truncated]"

                fetched.append(RepoFile(path=path, content=content, size=len(content)))
                budget -= len(content)

            except (httpx.HTTPStatusError, UnicodeDecodeError, Exception):
                continue

        ctx.files = fetched
        return ctx



def _should_skip_path(path: str) -> bool:
    """Return True if this path should be excluded entirely."""
    parts = path.split("/")

    # Skip if any directory component is in SKIP_DIRS
    for part in parts[:-1]:
        if part.lower() in SKIP_DIRS or part.startswith("."):
            return True

    filename = parts[-1].lower()

    if filename in SKIP_FILENAMES:
        return True

    ext = "." + filename.rsplit(".", 1)[-1] if "." in filename else ""
    if ext in SKIP_EXTENSIONS:
        return True

    return False


def _tier(path: str) -> int:
    """Return priority tier (1 = highest) for a file path."""
    filename = path.split("/")[-1].lower()
    if filename in TIER1_NAMES:
        return 1
    for pattern in TIER2_PATTERNS:
        if re.match(pattern, path, re.IGNORECASE):
            return 2
    ext = "." + filename.rsplit(".", 1)[-1] if "." in filename else ""
    if ext in SOURCE_EXTENSIONS:
        return 3
    return 4


def _make_headers(github_token: Optional[str]) -> dict:
    h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if github_token:
        h["Authorization"] = f"Bearer {github_token}"
    return h


async def _fetch(client: httpx.AsyncClient, url: str) -> dict | list:
    r = await client.get(url)
    r.raise_for_status()
    return r.json()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse_owner_repo(url: str) -> tuple[str, str]:
    """Extract (owner, repo) from a GitHub URL."""
    m = re.match(
        r"https?://github\.com/([A-Za-z0-9_.\-]+)/([A-Za-z0-9_.\-]+?)(?:\.git)?/?$",
        url.strip(),
    )
    if not m:
        raise ValueError(f"Not a valid GitHub repository URL: {url!r}")
    return m.group(1), m.group(2)


async def fetch_repo_context(
    url: str,
    max_context_chars: int = 80_000,
    github_token: Optional[str] = None,
) -> RepoContext:
    """
    Main entry point. Fetches metadata + selected file contents for a repo.
    """
    owner, repo = parse_owner_repo(url)
    headers = _make_headers(github_token)

    async with httpx.AsyncClient(headers=headers, timeout=20) as client:
        # 1. Metadata
        meta = await _fetch(client, f"{GITHUB_API}/repos/{owner}/{repo}")

        default_branch = meta.get("default_branch", "main")

        ctx = RepoContext(
            name=meta.get("full_name", f"{owner}/{repo}"),
            description=meta.get("description") or "",
            primary_language=meta.get("language"),
            topics=meta.get("topics", []),
            stars=meta.get("stargazers_count", 0),
            forks=meta.get("forks_count", 0),
            license=(meta.get("license") or {}).get("spdx_id"),
            default_branch=default_branch,
            tree=[],
            files=[],
        )

        # 2. Full file tree (flat, recursive)
        try:
            tree_data = await _fetch(
                client,
                f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/{default_branch}?recursive=1",
            )
            all_blobs = [
                item for item in tree_data.get("tree", [])
                if item.get("type") == "blob"
            ]
        except httpx.HTTPStatusError:
            all_blobs = []

        # 3. Filter and sort by tier
        candidates = []
        for blob in all_blobs:
            path = blob.get("path", "")
            if not _should_skip_path(path):
                candidates.append((path, blob.get("size", 0)))

        # Build the filtered tree (for structure description — all paths, no content)
        ctx.tree = [p for p, _ in candidates]

        # Sort: tier first, then by path depth (shallower = more important), then alpha
        candidates.sort(key=lambda x: (_tier(x[0]), x[0].count("/"), x[0]))

        # 4. Greedily fetch content within budget
        budget = max_context_chars
        fetched: list[RepoFile] = []

        for path, size in candidates:
            if size > 100_000:      # skip files > 100 KB individually
                continue
            if budget <= 0:
                break

            try:
                file_data = await _fetch(
                    client,
                    f"{GITHUB_API}/repos/{owner}/{repo}/contents/{path}",
                )
                if isinstance(file_data, list):
                    continue  # it's a directory listing, skip
                raw = file_data.get("content", "")
                if not raw:
                    continue
                content = base64.b64decode(raw).decode("utf-8", errors="replace")

                # Truncate individual files to 8 KB to spread budget across more files
                if len(content) > 8_000:
                    content = content[:8_000] + "\n... [truncated]"

                fetched.append(RepoFile(path=path, content=content, size=len(content)))
                budget -= len(content)

            except (httpx.HTTPStatusError, UnicodeDecodeError, Exception):
                continue

        ctx.files = fetched
        return ctx