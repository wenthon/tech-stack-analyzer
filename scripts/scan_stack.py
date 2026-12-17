#!/usr/bin/env python3
"""
Deterministic, stdlib-only tech stack scanner for repositories.
Collects exact manifest data, resolved lockfile versions, safe middleware hints,
and candidate encapsulated-component directories without external dependencies.
"""

import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import tomllib  # Python 3.11+
except ImportError:
    tomllib = None

IGNORE_DIRS = {
    ".git",
    ".svn",
    ".hg",
    "node_modules",
    "target",
    "build",
    "dist",
    "out",
    ".next",
    ".nuxt",
    ".output",
    ".turbo",
    ".cache",
    ".uni-cache",
    "unpackage",
    ".idea",
    ".vscode",
    ".venv",
    "venv",
    "__pycache__",
    "coverage",
    ".gradle",
    ".mvn",
}

SECRET_KEY_RE = re.compile(
    r"(password|passwd|pwd|secret|token|api[-_]?key|access[-_]?key|secret[-_]?key|private[-_]?key|credential|auth[-_]?key)",
    re.IGNORECASE,
)

JDBC_CRED_RE = re.compile(r"(password|user|username)=[^&\s;]+", re.IGNORECASE)


def rel_posix(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def read_text_safe(path: Path, max_bytes: int = 2_000_000) -> Optional[str]:
    try:
        if path.stat().st_size > max_bytes:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def strip_json_comments(text: str) -> str:
    """Strip // and /* */ comments and trailing commas for tsconfig/manifest JSONC."""
    out: List[str] = []
    i = 0
    n = len(text)
    in_str = False
    escape = False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            i += 1
        else:
            if ch == '"':
                in_str = True
                out.append(ch)
                i += 1
            elif ch == "/" and i + 1 < n and text[i + 1] == "/":
                i += 2
                while i < n and text[i] not in "\r\n":
                    i += 1
            elif ch == "/" and i + 1 < n and text[i + 1] == "*":
                i += 2
                while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                    i += 1
                i += 2
            else:
                out.append(ch)
                i += 1
    cleaned = "".join(out)
    cleaned = re.sub(r",(\s*[}\]])", r"\1", cleaned)
    return cleaned


def walk_repo(root: Path, max_depth: int = 12) -> List[Path]:
    files: List[Path] = []
    root_parts = len(root.resolve().parts)
    for dirpath, dirnames, filenames in os.walk(root):
        current = Path(dirpath)
        depth = len(current.resolve().parts) - root_parts
        dirnames[:] = sorted(
            d for d in dirnames if d not in IGNORE_DIRS and not d.startswith(".DS_Store")
        )
        if depth >= max_depth:
            dirnames[:] = []
        for fn in sorted(filenames):
            files.append(current / fn)
    return files


def xml_local_tag(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def xml_child_text(elem: ET.Element, name: str) -> Optional[str]:
    for child in elem:
        if xml_local_tag(child.tag) == name and child.text:
            return child.text.strip()
    return None


def xml_find_child(elem: ET.Element, name: str) -> Optional[ET.Element]:
    for child in elem:
        if xml_local_tag(child.tag) == name:
            return child
    return None


def resolve_maven_props(val: Optional[str], props: Dict[str, str]) -> Optional[str]:
    if not val:
        return val
    resolved = val
    for _ in range(5):
        changed = False

        def repl(m: re.Match) -> str:
            nonlocal changed
            key = m.group(1)
            if key in props:
                changed = True
                return props[key]
            return m.group(0)

        resolved = re.sub(r"\$\{([^}]+)\}", repl, resolved)
        if not changed:
            break
    return resolved


def parse_pom(path: Path, root: Path, inherited_props: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    text = read_text_safe(path)
    if not text:
        return {"file": rel_posix(path, root), "error": "unreadable"}
    try:
        tree_root = ET.fromstring(text)
    except ET.ParseError as exc:
        return {"file": rel_posix(path, root), "error": f"xml parse error: {exc}"}

    props: Dict[str, str] = dict(inherited_props or {})
    props_el = xml_find_child(tree_root, "properties")
    if props_el is not None:
        for child in props_el:
            tag = xml_local_tag(child.tag)
            if child.text is not None:
                props[tag] = child.text.strip()

    parent_info: Optional[Dict[str, Optional[str]]] = None
    parent_el = xml_find_child(tree_root, "parent")
    if parent_el is not None:
        parent_info = {
            "groupId": xml_child_text(parent_el, "groupId"),
            "artifactId": xml_child_text(parent_el, "artifactId"),
            "version": resolve_maven_props(xml_child_text(parent_el, "version"), props),
        }

    def parse_deps(container: Optional[ET.Element]) -> List[Dict[str, Optional[str]]]:
        deps: List[Dict[str, Optional[str]]] = []
        if container is None:
            return deps
        for dep in container:
            if xml_local_tag(dep.tag) != "dependency":
                continue
            raw_ver = xml_child_text(dep, "version")
            deps.append(
                {
                    "groupId": xml_child_text(dep, "groupId"),
                    "artifactId": xml_child_text(dep, "artifactId"),
                    "version": resolve_maven_props(raw_ver, props) if raw_ver else None,
                    "scope": xml_child_text(dep, "scope"),
                }
            )
        return deps

    deps = parse_deps(xml_find_child(tree_root, "dependencies"))
    dm_el = xml_find_child(tree_root, "dependencyManagement")
    managed_deps = parse_deps(xml_find_child(dm_el, "dependencies") if dm_el is not None else None)

    modules_el = xml_find_child(tree_root, "modules")
    modules = (
        [c.text.strip() for c in modules_el if xml_local_tag(c.tag) == "module" and c.text]
        if modules_el is not None
        else []
    )

    interesting_prop_keys = (
        "java.version",
        "maven.compiler.source",
        "maven.compiler.target",
        "maven.compiler.release",
        "project.build.sourceEncoding",
        "spring-boot.version",
        "spring.boot.version",
        "spring-cloud.version",
        "spring-cloud-alibaba.version",
        "mybatis-plus.version",
        "mybatis.version",
        "druid.version",
        "hutool.version",
        "sa-token.version",
        "knife4j.version",
        "fastjson.version",
        "fastjson2.version",
        "lombok.version",
        "redisson.version",
    )
    filtered_props = {
        k: resolve_maven_props(v, props)
        for k, v in props.items()
        if k in interesting_prop_keys or k.endswith(".version")
    }

    return {
        "file": rel_posix(path, root),
        "groupId": xml_child_text(tree_root, "groupId"),
        "artifactId": xml_child_text(tree_root, "artifactId"),
        "version": resolve_maven_props(xml_child_text(tree_root, "version"), props),
        "packaging": xml_child_text(tree_root, "packaging"),
        "parent": parent_info,
        "modules": modules,
        "properties": filtered_props,
        "dependencyManagement": managed_deps[:60],
        "dependencies": deps[:120],
    }


def parse_gradle(path: Path, root: Path) -> Dict[str, Any]:
    text = read_text_safe(path)
    if not text:
        return {"file": rel_posix(path, root), "error": "unreadable"}
    info: Dict[str, Any] = {"file": rel_posix(path, root)}
    java_hints: List[str] = []
    for pat in (
        r"sourceCompatibility\s*=?\s*['\"]?([^\s'\"]+)['\"]?",
        r"targetCompatibility\s*=?\s*['\"]?([^\s'\"]+)['\"]?",
        r"JavaLanguageVersion\.of\(\s*([^)]+)\s*\)",
        r"jvmToolchain\(\s*([^)]+)\s*\)",
    ):
        java_hints.extend(re.findall(pat, text))
    if java_hints:
        info["javaHints"] = sorted(set(java_hints))

    plugins = re.findall(
        r"id\s*\(?\s*['\"]([^'\"]+)['\"]\s*\)?(?:\s*version\s*['\"]([^'\"]+)['\"])?",
        text,
    )
    if plugins:
        info["plugins"] = [{"id": p[0], "version": p[1] or None} for p in plugins[:40]]

    deps = re.findall(
        r"(?:implementation|api|compileOnly|runtimeOnly|testImplementation|annotationProcessor)\s*\(?\s*['\"]([^:'\"]+:[^:'\"]+(?::[^'\"]+)?)['\"]",
        text,
    )
    if deps:
        info["dependencies"] = deps[:120]
    return info


def parse_libs_versions_toml(path: Path, root: Path) -> Dict[str, Any]:
    text = read_text_safe(path)
    if not text:
        return {"file": rel_posix(path, root), "error": "unreadable"}
    if tomllib is not None:
        try:
            data = tomllib.loads(text)
            return {
                "file": rel_posix(path, root),
                "versions": data.get("versions", {}),
                "libraries": data.get("libraries", {}),
                "plugins": data.get("plugins", {}),
            }
        except Exception:
            pass
    return {"file": rel_posix(path, root), "rawPreview": text[:3000]}


def parse_spring_config(path: Path, root: Path) -> Dict[str, Any]:
    text = read_text_safe(path, max_bytes=500_000)
    if not text:
        return {"file": rel_posix(path, root), "error": "unreadable"}
    interesting_lines: List[str] = []
    keywords = (
        "port",
        "datasource",
        "driver-class-name",
        "url",
        "redis",
        "lettuce",
        "jedis",
        "redisson",
        "kafka",
        "rabbitmq",
        "rocketmq",
        "pulsar",
        "nacos",
        "sentinel",
        "seata",
        "mybatis",
        "jpa",
        "hibernate",
        "druid",
        "hikari",
        "flyway",
        "liquibase",
        "mongodb",
        "elasticsearch",
        "active",
    )
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if SECRET_KEY_RE.search(stripped):
            continue
        lower = stripped.lower()
        if any(k in lower for k in keywords):
            safe_line = JDBC_CRED_RE.sub(r"\1=***", stripped)
            interesting_lines.append(safe_line[:240])
            if len(interesting_lines) >= 60:
                break
    return {"file": rel_posix(path, root), "hints": interesting_lines}


def parse_package_lock(path: Path) -> Dict[str, str]:
    text = read_text_safe(path, max_bytes=15_000_000)
    if not text:
        return {}
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {}
    resolved: Dict[str, str] = {}
    packages = data.get("packages")
    if isinstance(packages, dict):
        for pkg_path, meta in packages.items():
            if not pkg_path.startswith("node_modules/"):
                continue
            # Keep top-level node_modules/<name> to represent root resolved versions
            parts = pkg_path.split("node_modules/")
            if len(parts) == 2 and "/" not in parts[1].lstrip("@") or (
                len(parts) == 2 and parts[1].startswith("@") and parts[1].count("/") == 1
            ):
                name = parts[1]
                ver = meta.get("version")
                if name and ver and name not in resolved:
                    resolved[name] = ver
    deps = data.get("dependencies")
    if isinstance(deps, dict) and not resolved:
        for name, meta in deps.items():
            if isinstance(meta, dict) and meta.get("version"):
                resolved[name] = meta["version"]
    return resolved


def parse_pnpm_lock(path: Path) -> Dict[str, str]:
    text = read_text_safe(path, max_bytes=15_000_000)
    if not text:
        return {}
    resolved: Dict[str, str] = {}
    # Match pnpm v6/v9 importer dependency entries:
    #   vue:
    #     specifier: ^3.4.0
    #     version: 3.4.21
    # or older pnpm:  vue: 3.4.21
    lines = text.splitlines()
    current_pkg: Optional[str] = None
    in_deps_block = False
    for line in lines:
        if re.match(r"^\s*(dependencies|devDependencies|optionalDependencies):\s*$", line):
            in_deps_block = True
            current_pkg = None
            continue
        if re.match(r"^(packages|snapshots|importers|settings|lockfileVersion):", line):
            if not line.startswith("importers:"):
                in_deps_block = False
            current_pkg = None
            continue
        if in_deps_block:
            m_inline = re.match(r"^\s{2,6}['\"]?(@?[a-zA-Z0-9._\-/]+)['\"]?:\s*([0-9][^\s(]+)", line)
            if m_inline:
                pkg, ver = m_inline.group(1), m_inline.group(2)
                resolved.setdefault(pkg, ver.split("(")[0])
                continue
            m_key = re.match(r"^\s{2,6}['\"]?(@?[a-zA-Z0-9._\-/]+)['\"]?:\s*$", line)
            if m_key:
                current_pkg = m_key.group(1)
                continue
            m_ver = re.match(r"^\s{4,10}version:\s*['\"]?([^'\"\s(]+)", line)
            if m_ver and current_pkg:
                resolved.setdefault(current_pkg, m_ver.group(1))
    return resolved


def parse_yarn_lock(path: Path) -> Dict[str, str]:
    text = read_text_safe(path, max_bytes=15_000_000)
    if not text:
        return {}
    resolved: Dict[str, str] = {}
    current_names: List[str] = []
    for line in text.splitlines():
        if not line.startswith(" ") and line.endswith(":"):
            header = line[:-1].strip().strip('"')
            names = []
            for entry in header.split(","):
                entry = entry.strip().strip('"')
                if entry.startswith("@"):
                    idx = entry.find("@", 1)
                    if idx != -1:
                        names.append(entry[:idx])
                else:
                    idx = entry.find("@")
                    if idx != -1:
                        names.append(entry[:idx])
            current_names = names
        elif current_names:
            m = re.match(r'^\s+version(?::|\s+)\s*"?([^"\s]+)"?', line)
            if m:
                ver = m.group(1)
                for n in current_names:
                    resolved.setdefault(n, ver)
                current_names = []
    return resolved


def parse_package_json(path: Path, root: Path, lock_versions: Dict[str, str]) -> Dict[str, Any]:
    text = read_text_safe(path)
    if not text:
        return {"file": rel_posix(path, root), "error": "unreadable"}
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        return {"file": rel_posix(path, root), "error": f"json error: {exc}"}

    def attach_locked(dep_map: Optional[Dict[str, str]]) -> Dict[str, Dict[str, Optional[str]]]:
        out: Dict[str, Dict[str, Optional[str]]] = {}
        if not isinstance(dep_map, dict):
            return out
        for name, declared in dep_map.items():
            out[name] = {
                "declared": str(declared),
                "locked": lock_versions.get(name),
            }
        return out

    return {
        "file": rel_posix(path, root),
        "name": data.get("name"),
        "version": data.get("version"),
        "private": data.get("private"),
        "type": data.get("type"),
        "packageManager": data.get("packageManager"),
        "engines": data.get("engines"),
        "workspaces": data.get("workspaces"),
        "scripts": data.get("scripts"),
        "dependencies": attach_locked(data.get("dependencies")),
        "devDependencies": attach_locked(data.get("devDependencies")),
        "peerDependencies": attach_locked(data.get("peerDependencies")),
    }


def parse_tsconfig(path: Path, root: Path) -> Dict[str, Any]:
    text = read_text_safe(path)
    if not text:
        return {"file": rel_posix(path, root), "error": "unreadable"}
    try:
        data = json.loads(strip_json_comments(text))
    except json.JSONDecodeError:
        return {"file": rel_posix(path, root), "rawPreview": text[:1500]}
    co = data.get("compilerOptions", {})
    keys = (
        "target",
        "module",
        "moduleResolution",
        "jsx",
        "strict",
        "noImplicitAny",
        "strictNullChecks",
        "baseUrl",
        "paths",
        "types",
    )
    return {
        "file": rel_posix(path, root),
        "extends": data.get("extends"),
        "compilerOptions": {k: co[k] for k in keys if k in co},
    }


def parse_docker_file(path: Path, root: Path) -> Dict[str, Any]:
    text = read_text_safe(path, max_bytes=300_000)
    if not text:
        return {"file": rel_posix(path, root), "error": "unreadable"}
    froms = [
        line.strip()
        for line in text.splitlines()
        if re.match(r"^\s*FROM\s+", line, re.IGNORECASE)
    ]
    return {"file": rel_posix(path, root), "baseImages": froms}


def parse_compose_file(path: Path, root: Path) -> Dict[str, Any]:
    text = read_text_safe(path, max_bytes=500_000)
    if not text:
        return {"file": rel_posix(path, root), "error": "unreadable"}
    images: List[str] = []
    for line in text.splitlines():
        m = re.match(r"^\s*image:\s*['\"]?([^'\"#\s]+)", line)
        if m:
            images.append(m.group(1))
    return {"file": rel_posix(path, root), "images": images}


def parse_python_manifest(path: Path, root: Path) -> Dict[str, Any]:
    text = read_text_safe(path, max_bytes=500_000)
    if not text:
        return {"file": rel_posix(path, root), "error": "unreadable"}
    if path.name == "pyproject.toml" and tomllib is not None:
        try:
            data = tomllib.loads(text)
            proj = data.get("project", {})
            poetry = data.get("tool", {}).get("poetry", {})
            return {
                "file": rel_posix(path, root),
                "name": proj.get("name") or poetry.get("name"),
                "requiresPython": proj.get("requires-python") or poetry.get("dependencies", {}).get("python"),
                "dependencies": proj.get("dependencies") or poetry.get("dependencies"),
                "optionalDependencies": proj.get("optional-dependencies"),
            }
        except Exception:
            pass
    lines = [
        l.strip()
        for l in text.splitlines()
        if l.strip() and not l.strip().startswith("#")
    ]
    return {"file": rel_posix(path, root), "entries": lines[:120]}


def parse_go_mod(path: Path, root: Path) -> Dict[str, Any]:
    text = read_text_safe(path)
    if not text:
        return {"file": rel_posix(path, root), "error": "unreadable"}
    mod = re.search(r"^module\s+(\S+)", text, re.MULTILINE)
    go_ver = re.search(r"^go\s+(\S+)", text, re.MULTILINE)
    reqs = re.findall(r"^\s*([a-zA-Z0-9.\-_/]+\s+v[^\s/]+)", text, re.MULTILINE)
    return {
        "file": rel_posix(path, root),
        "module": mod.group(1) if mod else None,
        "goVersion": go_ver.group(1) if go_ver else None,
        "requires": [r.strip() for r in reqs[:100]],
    }


def scan_repository(root: Path) -> Dict[str, Any]:
    all_files = walk_repo(root)

    # First collect lockfile resolved versions per directory
    lock_versions_by_dir: Dict[Path, Dict[str, str]] = {}
    for f in all_files:
        if f.name == "package-lock.json":
            lock_versions_by_dir.setdefault(f.parent, {}).update(parse_package_lock(f))
        elif f.name == "pnpm-lock.yaml":
            lock_versions_by_dir.setdefault(f.parent, {}).update(parse_pnpm_lock(f))
        elif f.name == "yarn.lock":
            lock_versions_by_dir.setdefault(f.parent, {}).update(parse_yarn_lock(f))

    def nearest_lock_versions(pkg_dir: Path) -> Dict[str, str]:
        cur = pkg_dir.resolve()
        root_res = root.resolve()
        while True:
            if cur in lock_versions_by_dir:
                return lock_versions_by_dir[cur]
            if cur == root_res or cur.parent == cur:
                break
            cur = cur.parent
        return {}

    result: Dict[str, Any] = {
        "projectRoot": str(root.resolve()),
        "topLevelEntries": sorted(
            p.name + ("/" if p.is_dir() else "")
            for p in root.iterdir()
            if p.name not in IGNORE_DIRS
        ),
        "existingGuidelineFiles": [],
        "java": {
            "pomFiles": [],
            "gradleFiles": [],
            "versionCatalogs": [],
            "runtimeHints": {},
            "springConfigs": [],
            "localMavenParentPoms": [],
        },
        "frontend": {
            "packageJsonFiles": [],
            "tsconfigFiles": [],
            "runtimeAndToolingFiles": [],
            "uniAppManifests": [],
        },
        "otherStacks": {
            "python": [],
            "go": [],
            "rust": [],
        },
        "infrastructure": {
            "dockerfiles": [],
            "composeFiles": [],
            "ciFiles": [],
            "k8sFiles": [],
            "sqlOrMigrationFiles": [],
        },
        "customModuleCandidates": {
            "frontendComponents": [],
            "frontendHooksOrUtils": [],
            "frontendApiOrStoreOrRouter": [],
            "backendCommonOrCore": [],
        },
        "negativeSignals": {
            "hasFrontendPackageJson": False,
            "hasMavenWrapper": False,
            "hasGradleWrapper": False,
            "hasDockerCompose": False,
            "hasK8sManifests": False,
            "hasSwaggerOrKnife4jOrSpringDoc": False,
            "hasSpringCloudGateway": False,
            "hasMetaObjectHandlerOrTableLogic": False,
        },
    }

    # Pre-scan root pom properties if present
    root_pom = root / "pom.xml"
    root_pom_props: Dict[str, str] = {}
    if root_pom.exists():
        parsed_root_pom = parse_pom(root_pom, root)
        if "properties" in parsed_root_pom and isinstance(parsed_root_pom["properties"], dict):
            root_pom_props = {
                k: v for k, v in parsed_root_pom["properties"].items() if isinstance(v, str)
            }

    for f in all_files:
        rel = rel_posix(f, root)
        name = f.name
        lower_name = name.lower()

        # Existing guidelines / docs
        if name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", "README.md", "技术栈.md"):
            result["existingGuidelineFiles"].append(rel)

        # Java / JVM
        if name == "pom.xml":
            parsed_pom = parse_pom(f, root, root_pom_props)
            result["java"]["pomFiles"].append(parsed_pom)
            parent = parsed_pom.get("parent")
            if isinstance(parent, dict) and parent.get("groupId") and parent.get("artifactId") and parent.get("version"):
                m2_pom = (
                    Path.home()
                    / ".m2"
                    / "repository"
                    / Path(*parent["groupId"].split("."))
                    / parent["artifactId"]
                    / parent["version"]
                    / f"{parent['artifactId']}-{parent['version']}.pom"
                )
                if m2_pom.exists():
                    m2_str = str(m2_pom)
                    if m2_str not in result["java"]["localMavenParentPoms"]:
                        result["java"]["localMavenParentPoms"].append(m2_str)
        elif name in ("mvnw", "mvnw.cmd"):
            result["negativeSignals"]["hasMavenWrapper"] = True
        elif name in ("gradlew", "gradlew.bat"):
            result["negativeSignals"]["hasGradleWrapper"] = True
        elif name in ("build.gradle", "build.gradle.kts"):
            result["java"]["gradleFiles"].append(parse_gradle(f, root))
        elif name == "libs.versions.toml":
            result["java"]["versionCatalogs"].append(parse_libs_versions_toml(f, root))
        elif name in (".java-version", ".sdkmanrc", "gradle-wrapper.properties"):
            txt = read_text_safe(f, max_bytes=20_000)
            if txt is not None:
                result["java"]["runtimeHints"][rel] = txt.strip()[:500]
        elif re.match(r"^(application|bootstrap).*?\.(yml|yaml|properties)$", lower_name):
            result["java"]["springConfigs"].append(parse_spring_config(f, root))

        # Frontend / Node
        elif name == "package.json":
            result["frontend"]["packageJsonFiles"].append(
                parse_package_json(f, root, nearest_lock_versions(f.parent))
            )
        elif re.match(r"^tsconfig(\..+)?\.json$", lower_name):
            result["frontend"]["tsconfigFiles"].append(parse_tsconfig(f, root))
        elif name in (".nvmrc", ".node-version", ".npmrc"):
            txt = read_text_safe(f, max_bytes=20_000)
            if txt is not None and not SECRET_KEY_RE.search(txt):
                result["frontend"]["runtimeAndToolingFiles"].append(
                    {"file": rel, "content": txt.strip()[:500]}
                )
        elif (
            re.match(r"^(vite|webpack|vue|nuxt|next|rspack|rsbuild|babel|postcss|tailwind|uno|eslint|prettier|stylelint|commitlint)\.config\.", lower_name)
            or lower_name.startswith(".eslintrc")
            or lower_name.startswith(".prettierrc")
            or lower_name.startswith(".stylelintrc")
            or lower_name in ("biome.json", "biome.jsonc", "pnpm-workspace.yaml", "pages.json")
        ):
            result["frontend"]["runtimeAndToolingFiles"].append({"file": rel})
        elif name == "manifest.json" and "public/" not in rel:
            txt = read_text_safe(f, max_bytes=200_000)
            if txt and ("uni-app" in txt or "mp-weixin" in txt or "vueVersion" in txt or "appid" in txt):
                try:
                    mdata = json.loads(strip_json_comments(txt))
                    result["frontend"]["uniAppManifests"].append(
                        {
                            "file": rel,
                            "name": mdata.get("name"),
                            "vueVersion": mdata.get("vueVersion"),
                            "platforms": [
                                k
                                for k in ("app-plus", "h5", "mp-weixin", "mp-alipay", "quickapp")
                                if k in mdata
                            ],
                        }
                    )
                except json.JSONDecodeError:
                    result["frontend"]["uniAppManifests"].append({"file": rel})

        # Other stacks
        elif name == "pyproject.toml" or re.match(r"^requirements.*\.txt$", lower_name) or name == ".python-version":
            result["otherStacks"]["python"].append(parse_python_manifest(f, root))
        elif name == "go.mod":
            result["otherStacks"]["go"].append(parse_go_mod(f, root))
        elif name == "Cargo.toml":
            result["otherStacks"]["rust"].append(parse_python_manifest(f, root))

        # Infra
        elif lower_name.startswith("dockerfile"):
            result["infrastructure"]["dockerfiles"].append(parse_docker_file(f, root))
        elif re.match(r"^(docker-)?compose.*\.ya?ml$", lower_name):
            result["infrastructure"]["composeFiles"].append(parse_compose_file(f, root))
            result["negativeSignals"]["hasDockerCompose"] = True
        elif ".github/workflows/" in rel or name in (".gitlab-ci.yml", "Jenkinsfile"):
            result["infrastructure"]["ciFiles"].append(rel)
        elif ("/k8s/" in f"/{rel.lower()}" or name == "Chart.yaml") and len(result["infrastructure"]["k8sFiles"]) < 40:
            result["infrastructure"]["k8sFiles"].append(rel)
            result["negativeSignals"]["hasK8sManifests"] = True
        elif re.search(r"(db/migration|liquibase|prisma/schema\.prisma|drizzle|doc/sql)", rel, re.IGNORECASE):
            if len(result["infrastructure"]["sqlOrMigrationFiles"]) < 40:
                result["infrastructure"]["sqlOrMigrationFiles"].append(rel)

        # Custom encapsulated component / module candidates
        rel_lower = rel.lower()
        if any(seg in rel_lower for seg in ("/components/", "/src/components/", "components/")):
            if not rel_lower.startswith("node_modules/") and len(result["customModuleCandidates"]["frontendComponents"]) < 80:
                result["customModuleCandidates"]["frontendComponents"].append(rel)
        elif any(seg in rel_lower for seg in ("/composables/", "/hooks/", "/utils/", "/directives/", "src/composables/", "src/hooks/", "src/utils/")):
            if len(result["customModuleCandidates"]["frontendHooksOrUtils"]) < 80:
                result["customModuleCandidates"]["frontendHooksOrUtils"].append(rel)
        elif any(seg in rel_lower for seg in ("/api/", "/stores/", "/store/", "/router/", "/layouts/")):
            if len(result["customModuleCandidates"]["frontendApiOrStoreOrRouter"]) < 80:
                result["customModuleCandidates"]["frontendApiOrStoreOrRouter"].append(rel)
        elif lower_name.endswith(".java") or lower_name.endswith(".kt"):
            if any(
                kw in rel_lower
                for kw in (
                    "/common/",
                    "/framework/",
                    "/core/",
                    "exceptionhandler",
                    "interceptor",
                    "aspect",
                    "filter",
                    "baseentity",
                    "result.",
                    "metaobjecthandler",
                )
            ) and len(result["customModuleCandidates"]["backendCommonOrCore"]) < 80:
                result["customModuleCandidates"]["backendCommonOrCore"].append(rel)
            if not result["negativeSignals"]["hasMetaObjectHandlerOrTableLogic"]:
                jtxt = read_text_safe(f, max_bytes=200_000)
                if jtxt and ("@TableLogic" in jtxt or "MetaObjectHandler" in jtxt):
                    result["negativeSignals"]["hasMetaObjectHandlerOrTableLogic"] = True

    result["negativeSignals"]["hasFrontendPackageJson"] = bool(result["frontend"]["packageJsonFiles"])
    for pom in result["java"]["pomFiles"]:
        for dep in pom.get("dependencies", []) + pom.get("dependencyManagement", []):
            aid = (dep.get("artifactId") or "").lower()
            if any(k in aid for k in ("knife4j", "springdoc", "springfox", "swagger")):
                result["negativeSignals"]["hasSwaggerOrKnife4jOrSpringDoc"] = True
            if "spring-cloud-starter-gateway" in aid:
                result["negativeSignals"]["hasSpringCloudGateway"] = True

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan repository tech stack into structured JSON.")
    parser.add_argument("project_root", nargs="?", default=".", help="Path to project root")
    parser.add_argument("--out", help="Optional path to write JSON output")
    args = parser.parse_args()

    root = Path(args.project_root).resolve()
    if not root.exists() or not root.is_dir():
        print(f"Error: invalid directory: {root}", file=sys.stderr)
        return 1

    data = scan_repository(root)
    output = json.dumps(data, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(output, encoding="utf-8")
    else:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
