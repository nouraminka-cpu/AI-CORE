@echo off
title AI CORE Brain - keep this window open
set "APP=%~dp0"
set "DIR=%LOCALAPPDATA%\AI_CORE_MODEL"
set "URL=https://github.com/ggml-org/llama.cpp/releases/download/b13041/llama-b13041-bin-win-cpu-x64.zip"
if not exist "%DIR%\fast" mkdir "%DIR%\fast"
cd /d "%DIR%"
if not exist model.gguf call :get model.gguf https://huggingface.co/unsloth/Qwen3.5-0.8B-GGUF/resolve/main/Qwen3.5-0.8B-Q4_K_M.gguf || goto fail
if exist fast\llama-server.exe goto run
if not exist engine.zip call :get engine.zip %URL% || goto slow
tar -xf engine.zip -C fast || goto slow
:run
copy /y "%APP%python\vcruntime140*.dll" fast >nul
copy /y "%APP%python\msvcp140*.dll" fast >nul
echo Starting the fast engine. Keep this window open.
fast\llama-server.exe -m model.gguf --port 8080 -c 2048 -t 2 -np 1 --reasoning-budget 0
echo The fast engine stopped. Take a photo of this window.
pause
:slow
if not exist koboldcpp-nocuda.exe goto fail
echo Trying the old slow engine...
koboldcpp-nocuda.exe --model model.gguf --failsafe --threads 2 --contextsize 2048 --port 8080
:fail
echo Something went wrong. Send a photo of this window.
pause
exit /b
:get
echo Downloading %1 (only once)...
curl -L -f -C - -o %1.part %2 || exit /b 1
ren %1.part %1
exit /b 0
