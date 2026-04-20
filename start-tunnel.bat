@echo off

echo Starting Cloudflare tunnel...

call "path to cloudflared.exe" tunnel --url http://localhost:5173

pause