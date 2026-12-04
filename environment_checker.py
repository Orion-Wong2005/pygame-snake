import sys
import subprocess
import importlib.util
import os


class Colors:
    """控制台颜色输出"""
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BLUE = "\033[94m"
    RESET = "\033[0m"


def init_console_colors():
    """初始化控制台颜色支持（Windows兼容）"""
    if sys.platform == "win32":
        os.system("color")


def print_info(msg):
    """打印信息"""
    print(f"{Colors.BLUE}[INFO]{Colors.RESET} {msg}")


def print_success(msg):
    """打印成功信息"""
    print(f"{Colors.GREEN}[SUCCESS]{Colors.RESET} {msg}")


def print_warning(msg):
    """打印警告信息"""
    print(f"{Colors.YELLOW}[WARNING]{Colors.RESET} {msg}")


def print_error(msg):
    """打印错误信息"""
    print(f"{Colors.RED}[ERROR]{Colors.RESET} {msg}")


def check_python_version(min_version=(3, 6)):
    """
    检查Python版本是否符合要求
    
    Args:
        min_version: 最低Python版本元组，如(3, 6)
    
    Returns:
        bool: 版本是否符合要求
    """
    current = sys.version_info
    if current < min_version:
        print_error(f"Python版本过低！需要 {min_version[0]}.{min_version[1]} 或更高")
        print_error(f"当前版本：{current.major}.{current.minor}.{current.micro}")
        input("\n按回车键退出...")
        sys.exit(1)
    print_success(f"Python版本检查通过：{current.major}.{current.minor}.{current.micro}")
    return True


def is_package_installed(package_name):
    """
    检查指定包是否已安装
    
    Args:
        package_name: 包名
    
    Returns:
        bool: 是否已安装
    """
    return importlib.util.find_spec(package_name) is not None


def install_package(package_name, pip_source="https://pypi.tuna.tsinghua.edu.cn/simple"):
    """
    使用指定源安装Python包
    
    Args:
        package_name: 包名
        pip_source: pip镜像源
    
    Returns:
        bool: 安装是否成功
    """
    print_info(f"正在安装 {package_name}...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", package_name, "-i", pip_source],
            check=True,
            capture_output=True,
            text=True
        )
        print_success(f"{package_name} 安装成功！")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"{package_name} 安装失败！")
        print_error(f"错误信息：{e.stderr}")
        return False


def check_and_install_dependencies(packages, pip_source="https://pypi.tuna.tsinghua.edu.cn/simple"):
    """
    检查并安装所有依赖包
    
    Args:
        packages: 需要检查的包名列表
        pip_source: pip镜像源
    
    Returns:
        bool: 所有依赖是否安装成功
    """
    print_info("正在检查依赖包...")
    all_installed = True
    for package in packages:
        if is_package_installed(package):
            print_success(f"{package} 已安装")
        else:
            print_warning(f"{package} 未找到，正在自动安装...")
            if not install_package(package, pip_source):
                all_installed = False
    
    if not all_installed:
        print_error("部分依赖安装失败，请手动运行：")
        print_error(f"pip install {' '.join(packages)} -i {pip_source}")
        input("\n按回车键退出...")
        sys.exit(1)
    print_success("所有依赖检查通过！")
    return True


def check_file_exists(file_path, file_description="文件"):
    """
    检查文件是否存在
    
    Args:
        file_path: 文件路径
        file_description: 文件描述（用于错误信息）
    
    Returns:
        bool: 文件是否存在
    """
    if not os.path.exists(file_path):
        print_error(f"{file_description} {file_path} 不存在！")
        input("\n按回车键退出...")
        sys.exit(1)
    print_success(f"{file_description} 检查通过")
    return True
