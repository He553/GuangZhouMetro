import os
import subprocess
import sys
from pathlib import Path


def setup_environment():
    """手动设置 PATH 以确保找到 Node.js 和 npm"""
    node_paths = [
        "/usr/local/bin",
        "C:\\Program Files\\nodejs",
        os.path.expanduser("~/.nvm/versions/node/v*/bin")
    ]
    for path in node_paths:
        if os.path.exists(path):
            os.environ["PATH"] = f"{path}{os.pathsep}{os.environ['PATH']}"


def check_node_installed():
    """检查 Node.js 和 npm 是否可用"""
    try:
        # 尝试直接调用
        subprocess.run(["node", "--version"], check=True, capture_output=True, shell=True)
        subprocess.run(["npm", "--version"], check=True, capture_output=True, shell=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        # 尝试通过 where/which 查找
        try:
            if sys.platform == "win32":
                find_cmd = "where"
            else:
                find_cmd = "which"
            node_path = subprocess.run([find_cmd, "node"], capture_output=True, text=True).stdout.strip()
            npm_path = subprocess.run([find_cmd, "npm"], capture_output=True, text=True).stdout.strip()
            if node_path and npm_path:
                print(f"找到 Node.js: {node_path}")
                print(f"找到 npm: {npm_path}")
                return True
        except:
            pass
        return False


def main():
    setup_environment()

    if not check_node_installed():
        print("错误: 未找到 Node.js 或 npm。")
        print("请确认 Node.js 已安装并添加到 PATH，或手动指定路径。")
        sys.exit(1)

    frontend_dir = Path(__file__).parent / "frontend"
    if not (frontend_dir / "package.json").exists():
        print(f"错误: 未找到 package.json 在 {frontend_dir}")
        sys.exit(1)

    print("启动前端服务...")
    subprocess.run(["npm", "run", "dev"], cwd=frontend_dir, shell=True)


if __name__ == "__main__":
    main()