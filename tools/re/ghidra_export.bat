@echo off
rem  Exports the analysed project as text: out\ghidra\export\decomp.c, functions.tsv, strings.tsv
setlocal
cd /d "%~dp0..\.."
set "DEV=D:\claude\Headhunter\headhunter-enhanced\devtools"
for /d %%J in ("%DEV%\jdk-21*") do set "JAVA_HOME=%%J"
set "GHIDRA=%DEV%\ghidra_12.1.4_PUBLIC"
call "%GHIDRA%\support\analyzeHeadless.bat" "%CD%\out\ghidra" roadwarrior ^
    -process SLPS_204.81 -noanalysis -readOnly ^
    -scriptPath "%CD%\tools\re\ghidra" -postScript ExportAll.java "%CD%\out\ghidra\export" ^
    -log "%CD%\out\ghidra\export.log" || exit /b 1
exit /b 0
