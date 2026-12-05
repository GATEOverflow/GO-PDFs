@echo off
setlocal

echo Running: 
echo %MLC_RUN_CMD%
echo.

if /I not "%MLC_FAKE_RUN%"=="yes" (
    call %MLC_RUN_CMD%
    if errorlevel 1 (
        if defined MLC_GO_PDF_CSS_PATH del /q "%MLC_GO_PDF_CSS_PATH"
        exit /b 1
    )
)

if defined MLC_GO_PDF_CSS_PATH del /q "%MLC_GO_PDF_CSS_PATH"
endlocal
