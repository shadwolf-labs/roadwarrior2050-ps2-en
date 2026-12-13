@echo off
rem  Loads the game program (work\disc\SLPS_204.81) into a Ghidra project out\ghidra\roadwarrior.gpr and analyses
rem  it ($gp = 0x36A870, set at $100170 by the start-up code). Ghidra 12.1.4 + Java 21 + Emotion Engine add-on: Headhunter's devtools copy (run only, never edited;
rem  Yamato game 1's copy no longer exists). Console only, no windows.
setlocal
cd /d "%~dp0..\.."
set "DEV=D:\claude\Headhunter\headhunter-enhanced\devtools"
for /d %%J in ("%DEV%\jdk-21*") do set "JAVA_HOME=%%J"
set "GHIDRA=%DEV%\ghidra_12.1.4_PUBLIC"
set "PROGRAM=%CD%\work\disc\SLPS_204.81"
if not exist "out\ghidra" mkdir "out\ghidra"
call "%GHIDRA%\support\analyzeHeadless.bat" "%CD%\out\ghidra" roadwarrior ^
    -import "%PROGRAM%" -overwrite -processor r5900:LE:32:default ^
    -scriptPath "%CD%\tools\re\ghidra" -preScript SetGp.java 0x36A870 ^
    -postScript ProgramStats.java -log "%CD%\out\ghidra\import.log" || exit /b 1
exit /b 0
