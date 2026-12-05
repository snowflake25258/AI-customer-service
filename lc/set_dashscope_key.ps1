# 永久配置百炼（DashScope）API Key 到用户环境变量
# 用法：右键「使用 PowerShell 运行」，或 powershell -ExecutionPolicy Bypass -File set_dashscope_key.ps1
# 说明：输入过程不回显；写完注册表后新开终端即生效（当前窗口需重开）

$ErrorActionPreference = 'Stop'

Write-Host '==================================================' -ForegroundColor Cyan
Write-Host ' 配置百炼 API Key（DASHSCOPE_API_KEY，用户级永久）' -ForegroundColor Cyan
Write-Host '==================================================' -ForegroundColor Cyan
Write-Host ''
Write-Host '去哪里拿 Key（免费额度即可）：' -ForegroundColor Yellow
Write-Host '  1) 打开 https://bailian.console.aliyun.com/  登录（需实名）'
Write-Host '  2) 右上角「API-KEY」→「创建我的 API-KEY」'
Write-Host '  3) 复制形如 sk-xxxxxxxx 的字符串'
Write-Host ''

$sec = Read-Host -Prompt '把 Key 粘贴到这里（回车确认，输入不回显）' -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
try {
    $key = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
}

$key = ($key -replace '\s', '').Trim()
if ($key.Length -lt 20) {
    Write-Host ''
    Write-Host "Key 看起来不对（长度 $($key.Length)），已中止，未写入任何东西。" -ForegroundColor Red
    exit 1
}

# 直接写 HKCU\Environment（等价于「系统属性 → 环境变量 → 用户变量」）
Set-ItemProperty -Path 'HKCU:\Environment' -Name 'DASHSCOPE_API_KEY' -Value $key -Type String
Set-ItemProperty -Path 'HKCU:\Environment' -Name 'DASHSCOPE_MODEL' -Value 'qwen-turbo' -Type String
$env:DASHSCOPE_API_KEY = $key

Write-Host ''
Write-Host '已写入用户环境变量：' -ForegroundColor Green
Write-Host ("  DASHSCOPE_API_KEY = {0}*********（共 {1} 位）" -f $key.Substring(0, [Math]::Min(10, $key.Length)), $key.Length)
Write-Host '  DASHSCOPE_MODEL   = qwen-turbo'
Write-Host ''
Write-Host '注意：已经开着的 终端 / VS Code / PyCharm 需要重开才会读到新变量。' -ForegroundColor Yellow
Write-Host '新开一个 cmd 窗口，执行下面这句就是老师要的截图：' -ForegroundColor Yellow
Write-Host '  echo 百炼 API Key 永久配置为：%DASHSCOPE_API_KEY:~0,10%*********'
Write-Host ''
Read-Host '按回车退出'
