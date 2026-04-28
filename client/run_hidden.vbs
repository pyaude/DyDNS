' 这个 VBS 脚本可以隐藏黑色的 CMD 窗口，让 client.bat 在后台默默运行
Set WshShell = CreateObject("WScript.Shell")
' 请将下方的路径替换为 client.bat 的绝对路径
WshShell.Run chr(34) & "E:\workspace\DyDNS\client\client.bat" & Chr(34), 0
Set WshShell = Nothing
