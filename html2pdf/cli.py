# html2pdf/cli.py

import os
import sys
import shutil
import subprocess
import platform
import argparse
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
from weasyprint import HTML, CSS

TEMP_DIR = "temp_html2pdf"

def check_command(cmd):
    """检查系统命令是否存在"""
    return shutil.which(cmd) is not None

def check_python_package(name, import_name=None):
    """检查 Python 包是否安装"""
    try:
        __import__(import_name or name)
        return True
    except ImportError:
        return False

def suggest_install():
    """检查并自动安装 Python 依赖"""
    missing = []
    deps = [("requests", "requests"), ("beautifulsoup4", "bs4"), ("weasyprint", "weasyprint")]
    for pkg, imp in deps:
        if not check_python_package(pkg, imp):
            missing.append(pkg)

    if not missing:
        return True

    print("❌ 缺少 Python 依赖包：", ", ".join(missing))
    print("🔧 正在自动安装缺失的依赖...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing)
        print("✅ 依赖已安装，继续...")
        return True
    except Exception as e:
        print(f"❌ 自动安装失败: {e}")
        print("📌 请手动运行以下命令安装依赖后重试：")
        print(f"   pip install {' '.join(missing)}")
        sys.exit(1)

def warn_system_deps():
    """提示系统级依赖（主要针对 Linux）"""
    system = platform.system()
    if system == "Linux" or "WSL" in platform.version():
        if not check_command("pkg-config"):
            print("⚠️  建议安装 pkg-config 以检测图形库")
            print("   sudo apt install pkg-config")
        else:
            libs = ["cairo", "pango", "gdk-pixbuf-2.0"]
            missing = []
            for lib in libs:
                # 使用更准确的检查方式
                result = subprocess.run(["pkg-config", "--exists", lib], capture_output=True)
                if result.returncode != 0:
                    missing.append(lib)
            if missing:
                print("⚠️  缺少系统图形库（影响 PDF 渲染）:")
                print("   sudo apt install libcairo2 libpango-1.0-0 libgdk-pixbuf-2.0-0")
                print("🔧 正在自动安装系统依赖...")
                try:
                    subprocess.check_call(["sudo", "apt", "update"])
                    subprocess.check_call([
                        "sudo", "apt", "install", "-y",
                        "libcairo2", "libpango-1.0-0", "libgdk-pixbuf-2.0-0"
                    ])
                    print("✅ 系统依赖已安装")
                except Exception as e:
                    print(f"❌ 系统依赖自动安装失败: {e}")
                    print("📌 请手动运行以下命令安装系统依赖：")
                    print("   sudo apt install libcairo2 libpango-1.0-0 libgdk-pixbuf-2.0-0")
            else:
                # 库都存在，不显示任何消息
                pass
    elif system == "Darwin":
        if not check_command("brew"):
            print("⚠️  建议安装 Homebrew: https://brew.sh")
        else:
            print("💡 macOS 用户建议运行：")
            print("   brew install cairo pango gdk-pixbuf libffi")

def download_and_convert(url, output_pdf):
    """下载页面 + 资源，并生成 PDF"""
    session = requests.Session()
    session.headers.update({'User-Agent': 'Mozilla/5.0 (compatible; html2pdf)'})
    
    print(f"📥 正在下载页面: {url}")
    try:
        res = session.get(url, timeout=30)
        res.raise_for_status()
        res.encoding = res.apparent_encoding
    except requests.RequestException as e:
        raise RuntimeError(f"下载失败: {e}")

    soup = BeautifulSoup(res.text, 'html.parser')
    base_url = url

    # 创建临时目录
    shutil.rmtree(TEMP_DIR, ignore_errors=True)
    os.makedirs(TEMP_DIR, exist_ok=True)

    # 下载并重写资源路径
    def download_resource(tag, attr, subdir):
        elements = soup.find_all(tag, {attr: True})
        for el in elements:
            src = el[attr]
            if src.startswith(('http://', 'https://', '//')):
                full_url = urljoin(base_url, src)
            else:
                full_url = urljoin(base_url, src)
            parsed = urlparse(full_url)
            if not parsed.scheme:
                continue  # 跳过无效链接

            ext = os.path.splitext(parsed.path)[1].lower()
            if ext not in ('.css', '.js', '.png', '.jpg', '.jpeg', '.svg', '.gif', '.webp'):
                if tag == 'link':
                    ext = '.css'
                elif tag == 'script':
                    ext = '.js'
                elif tag == 'img':
                    ext = '.png'

            basename = os.path.basename(parsed.path) or f"resource_{hash(full_url)}"
            filename = f"{subdir}/{basename}{ext}" if not basename.endswith(ext) else f"{subdir}/{basename}"
            local_path = os.path.join(TEMP_DIR, filename)

            try:
                r = session.get(full_url)
                r.raise_for_status()
                os.makedirs(os.path.dirname(local_path), exist_ok=True)
                with open(local_path, 'wb') as f:
                    f.write(r.content)
                el[attr] = filename
                print(f"✅ {subdir.upper()}: {full_url} → {filename}")
            except Exception as ex:
                print(f"⚠️  跳过资源 {full_url}: {ex}")

    download_resource("link", "href", "css")
    download_resource("script", "src", "js")
    download_resource("img", "src", "img")

    # 保存合并 HTML（用于调试）
    merged_html = os.path.join(TEMP_DIR, "merged.html")
    with open(merged_html, 'w', encoding='utf-8') as f:
        f.write(str(soup))

    # 生成 PDF
    print("🖨️ 正在生成 PDF...")
    custom_css = CSS(string="""
        @page { margin: 1.5cm; size: A4; }
        body { font-family: sans-serif; line-height: 1.6; }
        pre, code { font-family: 'Courier New', monospace; }
        pre { background: #f8f8f8; padding: 12px; border-radius: 6px; overflow-x: auto; }
        code { background: #eee; padding: 2px 4px; border-radius: 3px; }
        img { max-width: 100%; height: auto; }
        a { color: #0066cc; text-decoration: none; }
    """)

    html_doc = HTML(string=str(soup), base_url=f"file://{os.path.abspath(TEMP_DIR)}/")
    html_doc.write_pdf(output_pdf, stylesheets=[custom_css])

def main():
    parser = argparse.ArgumentParser(
        description="将在线 HTML 页面（含资源）转换为 PDF",
        epilog="示例: html2pdf https://example.com/print.html -o doc.pdf"
    )
    parser.add_argument("url", help="目标网页 URL（建议使用 print.html 页面）")
    parser.add_argument("-o", "--output", default="output.pdf", help="输出 PDF 文件名（默认: output.pdf）")
    parser.add_argument("--no-cleanup", action="store_true", help="保留临时文件（用于调试）")

    args = parser.parse_args()

    print("🚀 html2pdf - 在线 HTML 转 PDF 工具")

    # 检查依赖
    suggest_install()
    warn_system_deps()

    try:
        download_and_convert(args.url, args.output)
        print(f"🎉 成功！PDF 已保存为: {os.path.abspath(args.output)}")
    except Exception as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        sys.exit(1)

    # 清理
    if not args.no_cleanup:
        shutil.rmtree(TEMP_DIR, ignore_errors=True)
        print("🧹 临时文件已清理")