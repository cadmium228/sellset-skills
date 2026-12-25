@echo off
setlocal
pushd "%~dp0"
if not exist "src\index.ts" (
  echo Add your Remotion entry point at src\index.ts before opening Studio.
  pause
  popd
  exit /b 1
)
if not exist "node_modules\.bin\remotion.cmd" (
  echo This project has no local Remotion installation. Run npm ci --ignore-scripts in the project folder first.
  pause
  popd
  exit /b 1
)
call ".\node_modules\.bin\remotion.cmd" studio src/index.ts
if errorlevel 1 pause
popd
endlocal
