@echo off
setlocal

set URL=http://localhost:11434/api/generate
set MODEL=qwen2.5:0.5b

curl.exe %URL% -d "{ \"model\": \"%MODEL%\", \"prompt\": \"What is your name?\", \"stream\": false, \"temperature\": 0.5 }"

pause