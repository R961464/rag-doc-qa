# Python 环境配置手册

## 一、为什么需要虚拟环境

每装一个新的 Python 项目，都要建一个独立的虚拟环境。原因是不同项目依赖的库版本可能冲突：项目 A 要 `requests 2.28`，项目 B 要 `requests 2.31`，装在同一个全局环境里就会打架。

虚拟环境的作用是：给每个项目一套独立的库，互不干扰。

## 二、创建虚拟环境

```powershell
python -m venv .venv
```

这会在当前目录生成一个 `.venv` 文件夹，里面有独立的 Python 解释器和 pip。

## 三、激活虚拟环境

Windows PowerShell：

```powershell
.venv\Scripts\activate
```

激活成功后，命令行前面会出现 `(.venv)` 前缀。

macOS / Linux：

```bash
source .venv/bin/activate
```

## 四、安装依赖

激活状态下执行：

```powershell
python -m pip install requests python-dotenv
```

注意要用 `python -m pip` 而不是直接 `pip`。原因是电脑上可能装了多个 Python，直接 `pip` 不一定装进当前激活的那个环境，导致程序运行时找不到包。

## 五、导出依赖清单

```powershell
pip freeze > requirements.txt
```

别人拿到你的项目后，执行 `pip install -r requirements.txt` 就能装出同样的环境。

## 六、常见错误

### ModuleNotFoundError: No module named 'xxx'

包没装到当前正在用的解释器里。排查三步：

1. 确认虚拟环境已激活（命令行有 `(.venv)`）
2. 执行 `python -c "import sys; print(sys.executable)"` 看当前用的是哪个 Python
3. 用 `python -m pip install 包名` 重新装

### 激活脚本被系统禁止

PowerShell 报「无法加载文件，因为在此系统上禁止运行脚本」。执行：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### .env 文件不生效

三个常见原因：

1. 文件名不对。Windows 默认隐藏扩展名，容易变成 `.env.txt`
2. 文件编码不是 UTF-8（记事本可能存成 UTF-16）
3. `=` 两边有空格，或者值被加了引号

## 七、检查清单

| 检查项 | 命令 | 期望结果 |
|---|---|---|
| Python 版本 | `python --version` | 3.10 以上 |
| 虚拟环境是否激活 | 看命令行前缀 | 有 `(.venv)` |
| 当前解释器路径 | `python -c "import sys; print(sys.executable)"` | 指向 .venv 下的 python.exe |
| 装了哪些包 | `pip list` | 能看到 requests 等 |
