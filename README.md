# 图片大小调整工具

一个简单实用的 Web 应用，用于将图片压缩到指定的文件大小，同时尽可能保持图片质量。适用于各种对上传图片大小有限制的场景。

## 功能特点

- **精确控制文件大小** - 通过二分查找算法，精确将图片压缩到目标大小
- **智能质量调整** - 自动在质量 1-95 之间寻找最佳参数
- **自动尺寸缩放** - 当质量调整无法达到目标时，自动缩小图片尺寸
- **支持多种格式** - 支持 JPEG、PNG、WebP 等常见图片格式
- **友好用户界面** - 支持拖拽上传、快捷大小按钮、实时预览压缩结果
- **纯本地处理** - 图片处理在服务器本地完成，保护隐私

## 快速开始

### 环境要求

- Python 3.8+
- [uv](https://docs.astral.sh/uv/)（推荐）或 pip

### 使用 uv 部署（推荐）

[uv](https://docs.astral.sh/uv/) 是当前最主流的 Python 包管理工具，比 pip 更快更可靠。

```bash
# 安装 uv（如果还没有）
curl -LsSf https://astral.sh/uv/install.sh | sh

# 进入项目目录
cd image_resize

# 使用 uv 创建虚拟环境并安装依赖
uv venv
uv pip install flask pillow

# 激活虚拟环境并运行
source .venv/bin/activate  # macOS/Linux
# 或 .venv\Scripts\activate  # Windows

python app.py
```

应用将在 http://localhost:5000 启动。

### 使用 pip 部署

```bash
# 进入项目目录
cd image_resize

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # macOS/Linux
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 运行应用
python app.py
```

### 常见问题

**Q: 为什么直接运行 `python app.py` 会报错？**

A: 现代 macOS/Linux 系统通常使用 Homebrew 安装 Python，这种 Python 环境是"外部管理的"（externally-managed），不允许直接使用 `pip install` 全局安装包，以避免破坏系统环境。

解决方法就是使用虚拟环境（venv）或 uv 工具，如上面的部署步骤所示。

**Q: `python` 命令找不到？**

A: 某些系统只有 `python3` 命令，没有 `python`。可以：
- 使用 `python3` 代替 `python`
- 或创建别名：`alias python=python3`

## 使用方法

1. 打开浏览器访问 http://localhost:5000
2. 点击或拖拽图片到上传区域
3. 输入目标文件大小（KB），或点击快捷按钮选择常用大小
4. 点击"开始压缩"按钮
5. 处理完成后点击"下载图片"

## 技术实现

### 压缩算法

1. **二分查找质量参数** - 在 JPEG 质量 1-95 之间进行二分查找，找到最接近目标大小的质量值
2. **尺寸缩放降级** - 当最低质量仍无法达到目标大小时，按比例缩小图片尺寸
3. **格式转换** - 自动将 PNG 等格式转换为 JPEG 以获得更好的压缩效果

### 技术栈

- **后端**: Flask + Pillow
- **前端**: 原生 HTML/CSS/JavaScript

## 项目结构

```
image_resize/
├── app.py              # Flask 应用主文件
├── requirements.txt    # Python 依赖
├── README.md           # 项目说明
├── .gitignore          # Git 忽略文件
├── templates/
│   └── index.html      # 前端页面
├── uploads/            # 上传文件临时目录（自动创建）
└── outputs/            # 处理后文件输出目录（自动创建）
```

## 配置说明

在 `app.py` 中可以修改以下配置：

```python
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 最大上传文件大小（默认 50MB）
```

## 注意事项

- 输出图片统一转换为 JPEG 格式
- PNG 图片的透明背景会转换为白色
- 过小的目标大小可能导致图片质量明显下降

## License

MIT