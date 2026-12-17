"""One optional default vault per user. A broken binding must never redirect a write."""
import json
import os
from pathlib import Path
import uuid

from vault import Vault, choose_root, identity, read, safe, save


def settings():
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    if not base.is_absolute():
        raise ValueError("XDG_CONFIG_HOME 需为绝对路径")
    if base.is_symlink():
        # An offline linked config directory is not an unbound user profile.
        try:
            base = base.resolve(strict=True)
        except (OSError, RuntimeError) as exc:
            raise ValueError(f"配置目录不可用 {base}") from exc
    path = safe(base, "knowledge-skill/config.json")
    try:
        path.lstat()
    except FileNotFoundError:
        return path, None, None
    text = read(path.parent, path.name)
    data = json.loads(text)
    if not (isinstance(data, dict) and data.keys() == {"default_vault", "vault_id"}
            and isinstance(data["default_vault"], str) and Path(data["default_vault"]).is_absolute()
            and str(uuid.UUID(str(data["vault_id"]))) == data["vault_id"]):
        raise ValueError(f"无法识别默认库配置，请检查 {path}")
    return path, text, data


def bind(root):
    vault = Vault(root)
    if vault.errors:
        raise ValueError("无法绑定，请先检查库结构 " + " / ".join(vault.errors))
    path, text, current = settings()
    data = dict(default_vault=str(root), vault_id=vault.id)
    if data != current:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        save(path.parent, path.name, json.dumps(data, ensure_ascii=False, indent=2) + "\n", text)
    return dict(status="bound", scope="global", path=str(root), vault_id=vault.id)


def unbind():
    path, text, _ = settings()
    if text is not None:
        path.unlink()
    return dict(status="unbound")


def locate(explicit):
    if explicit is not None:
        if not explicit.strip():
            raise ValueError("--vault 不能为空")
        root = choose_root(explicit)
        return root, "explicit", identity(root)
    _, _, current = settings()
    if current is None:
        root = choose_root(None)
        return root, "project", identity(root)
    root = Path(current["default_vault"])
    try:
        if root.resolve(strict=True) != root or identity(root) != current["vault_id"]:
            raise ValueError("路径或库 ID 与绑定不符")
    except (OSError, ValueError, RuntimeError) as exc:
        raise ValueError(f"默认库不可用 {root}，请核对后重新绑定或解除绑定。{exc}") from exc
    return root, "global", current["vault_id"]
