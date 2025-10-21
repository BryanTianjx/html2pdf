# html2pdf

[![PyPI](https://img.shields.io/pypi/v/html2pdf)](https://pypi.org/project/html2pdf/)
[![Python Version](https://img.shields.io/pypi/pyversions/html2pdf)](https://pypi.org/project/html2pdf/)
[![License](https://img.shields.io/pypi/l/html2pdf)](https://github.com/BryanTianjx/html2pdf/blob/main/LICENSE)

将在线 HTML 页面（含 CSS/图片）转换为高质量 PDF 的命令行工具。

## 功能特性

- 🖨️ 将任何在线 HTML 页面转换为高质量 PDF
- 📦 自动下载并嵌入 CSS 样式表、JavaScript 和图像资源
- 🎨 支持现代 CSS 特性（Flexbox、Grid、媒体查询等）
- 🌐 支持处理相对路径和绝对路径的资源链接
- ⚙️ 提供友好的命令行界面
- 🛠️ 自动检查并安装缺失的依赖项
- 🌍 支持跨平台使用（Windows、macOS、Linux）

## 安装指南

### 系统要求

- Python 3.7 或更高版本
- pip 包管理器

### 安装 html2pdf

```bash
pip install html2pdf
```

或者从源码安装：

```bash
git clone https://github.com/BryanTianjx/html2pdf.git
cd html2pdf
pip install -r requirements.txt
pip install -e .
```

### 系统依赖（重要）

html2pdf 依赖 WeasyPrint 库，而 WeasyPrint 需要一些系统级图形库：

#### Windows
Windows 用户通常不需要额外操作，Python 版本的 WeasyPrint 会自动处理依赖。

#### macOS
```bash
# 使用 Homebrew 安装
brew install cairo pango gdk-pixbuf libffi
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get install build-essential libcairo2 libpango-1.0-0 libgdk-pixbuf-0 libffi-dev shared-mime-info
```

## 使用方法

### 基本用法

```bash
html2pdf https://example.com/page.html -o output.pdf
```

### 命令行参数

```bash
usage: html2pdf [-h] [-o OUTPUT] [--no-cleanup] url

将在线 HTML 页面（含资源）转换为 PDF

positional arguments:
  url                   目标网页 URL（建议使用 print.html 页面）

optional arguments:
  -h, --help            显示帮助信息并退出
  -o OUTPUT, --output OUTPUT
                        输出 PDF 文件名（默认: output.pdf）
  --no-cleanup          保留临时文件（用于调试）
```

### 示例

```bash
# 转换网页并保存为指定文件
html2pdf https://example.com/report.html -o report.pdf

# 使用默认输出文件名 (output.pdf)
html2pdf https://example.com/article.html

# 保留临时文件用于调试
html2pdf https://example.com/page.html -o page.pdf --no-cleanup
```

## 工作原理

1. 下载指定 URL 的 HTML 内容
2. 分析并下载所有关联的 CSS、JavaScript 和图像资源
3. 重构 HTML 文档，将外部资源链接替换为本地路径
4. 使用 WeasyPrint 将处理后的 HTML 渲染为 PDF
5. 应用默认样式优化 PDF 输出效果

## 注意事项

- 本工具主要适用于静态 HTML 页面，对 JavaScript 动态生成的内容支持有限
- 对于复杂的动态页面，建议先在浏览器中渲染完整内容后再使用此工具
- 生成的 PDF 会保留原始页面的样式和布局
- 处理大型页面时可能需要较长时间，请耐心等待

## 故障排除

### 依赖安装问题

如果遇到依赖安装问题，可以尝试：

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 字体渲染问题

如果 PDF 中文字体显示异常，可以在系统中安装更多字体，或在代码中自定义字体配置。

### 网络连接问题

确保能够正常访问目标网址，必要时可以使用代理：

```bash
export HTTP_PROXY=http://proxy.server:port
export HTTPS_PROXY=https://proxy.server:port
html2pdf https://example.com/page.html -o output.pdf
```

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解更多详情。

## 贡献

欢迎提交 Issue 和 Pull Request 来改进本项目！

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 致谢

本项目使用了以下优秀的开源库：

- [WeasyPrint](https://weasyprint.org/) - PDF 生成引擎
- [Requests](https://docs.python-requests.org/en/master/) - HTTP 库
- [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) - HTML 解析库