import os, subprocess
from pathlib import Path
from config import load_tool_path

flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def sign_apk(keystore: Path, password: str, alias: str, apk_file: Path) -> str:
    java = load_tool_path("javaPath")
    apksigner_jar = load_tool_path("apksignerJarPath")

    print(f"[java] {java}")
    print(f"[apksigner.jar] {apksigner_jar}")
    print(f"[apk_file] {apk_file}")  

    if not java.exists() or not apksigner_jar.exists():
        return "Javaまたはapksigner.jar が見つかりません。config.jsonを確認してください。"
    try:
        result = subprocess.run(
            [
                str(java.resolve()),
                "-jar", str(apksigner_jar.resolve()),
                "sign",
                "--ks", str(keystore.resolve()),
                "--ks-pass", f"pass:{password}",
                "--ks-key-alias", alias,
                str(apk_file.resolve())
            ],
            capture_output=True,
            text=True,
            cwd=apksigner_jar.parent,
            creationflags=flags
        )
        return result.stdout if result.returncode == 0 else f"[署名エラー] {result.stderr}"
    except Exception as e:
        print(f"[署名エラー詳細] {e.stderr}")
        return f"[実行エラー] {str(e)}"


def sign_aab(keystore: Path, password: str, alias: str, aab_file: Path) -> str:
    jarsigner = load_tool_path("jarsignerPath")
    print(f"jarsigner: {jarsigner}, aab_file: {aab_file}")

    if not jarsigner.exists():
        return "jarsigner.exe が見つかりません。toolsフォルダまたはconfig.jsonを確認してください。"

    if not keystore.exists() or not aab_file.exists():
        return "ファイルパスが正しくありません。"
    
    try:
        result = subprocess.run(
            [
                str(jarsigner),
                "-verbose",
                "-keystore", str(keystore),
                "-storepass", password,
                str(aab_file),
                alias
            ],
            capture_output=True,
            text=True,
            creationflags=flags
        )
        print("[stdout]", result.stdout)
        print("[stderr]", result.stderr)
        print("[returncode]", result.returncode)

        if result.returncode == 0:
            return result.stdout + "\n" + result.stderr
        else:
            return f"[署名エラー] {result.stderr}"
    except Exception as e:
        return f"[実行エラー] {str(e)}"


def sign_file(keystore: Path, password: str, alias: str, target_file: Path) -> str:
   suffix = target_file.suffix.lower()
   if suffix == ".apk":
       return sign_apk(keystore, password, alias, target_file)
   elif suffix == ".aab":
       return sign_aab(keystore, password, alias, target_file)
   else:
       return "未対応のファイル形式です。APKまたはAABを選択してください。"


def verify_apk_signature(apksigner: Path, apk_file: Path) -> str:
    java = load_tool_path("javaPath")

    if not java.exists():
        return "Javaまたはapksigner.jar が見つかりません。"
    try:
        result = subprocess.run(
            [
                str(java.resolve()),
                "-jar", str(apksigner.resolve()),
                "verify",
                "--print-certs",
                "-v",
                str(apk_file.resolve()),
            ],
            capture_output=True,
            text=True,
            cwd=apksigner.parent,
            creationflags=flags
        )
        return result.stdout if result.returncode == 0 else f"[検証エラー] {result.stderr}"
    except Exception as e:
        return f"[実行エラー] {str(e)}"


def verify_aab_signature(keytool: Path, aab_file: Path)->str:
    try:
        result = subprocess.run(
            [
                str(keytool),
                "-printcert",
                "-jarfile",
                str(aab_file.resolve())
            ],
            capture_output=True,
            text=True,
            creationflags=flags
        )
        return result.stdout if result.returncode == 0 else f"[検証エラー] {result.stderr}"
    except Exception as e:
        return f"[実行エラー] {str(e)}"


def verify_signature(tool_paths: dict, target_file: Path) -> str:
    suffix = target_file.suffix.lower()
    if suffix == ".apk":
        apksigner = tool_paths.get("apksigner")
        return verify_apk_signature(apksigner, target_file)
    elif suffix == ".aab":
        keytool = tool_paths.get("keytool")
        return verify_aab_signature(keytool, target_file)
    else:
        return "未対応のファイル形式です。.apk または .aab を選択してください。"