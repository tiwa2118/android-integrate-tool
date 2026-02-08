import json
from pathlib import Path


CONFIG_PATH = Path.cwd().resolve() / "config" / "config.json"

def load_tool_path(tool_path: str) -> Path:
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                config = json.load(f)
                path_str = config.get(f"{tool_path}")
                if path_str:
                    return Path(path_str)
        except Exception as e:
            print(f"[Read config Error] {e}")
            
    return Path("")     # パスが未設定の場合は空を返す


def save_tool_path(tool_name: str, new_path: str):
    config = {}
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                config = json.load(f)
        except:
            pass
    config[f"{tool_name}"] = new_path
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)