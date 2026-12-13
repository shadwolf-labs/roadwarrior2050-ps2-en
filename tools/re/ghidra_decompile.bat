@echo off
rem  Decompile functions by address (creating them if analysis missed them) into out\ghidra\fn\ADDR.c
rem  usage: tools\re\ghidra_decompile.bat 001012e0 0010bbd0 ...
setlocal
cd /d "%~dp0..\.."
set "DEV=D:\claude\Headhunter\headhunter-enhanced\devtools"
for /d %%J in ("%DEV%\jdk-21*") do set "JAVA_HOME=%%J"
set "GHIDRA=%DEV%\ghidra_12.1.4_PUBLIC"
call "%GHIDRA%\support\analyzeHeadless.bat" "%CD%\out\ghidra" roadwarrior ^
    -process SLPS_204.81 -noanalysis ^
    -scriptPath "%CD%\tools\re\ghidra" -postScript DecompileList.java "%CD%\out\ghidra\fn" %* ^
    -log "%CD%\out\ghidra\decompile.log" || exit /b 1
exit /b 0
