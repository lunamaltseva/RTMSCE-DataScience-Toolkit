@echo off
REM RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
REM Quick smoke test: runs one example from each folder using the sample data.
REM Use this right after `pip install -r requirements.txt` to confirm everything works.
REM Charts are saved into %TEMP%\artemis_try_it.

setlocal
set OUT=%TEMP%\artemis_try_it
if not exist "%OUT%" mkdir "%OUT%"

cd /d "%~dp0"

if not exist "data\sample_sales.xlsx" (
    echo Generating sample data first...
    python data\make_sample_data.py
)

call :run charts\bar_chart.py             data\sample_sales.xlsx --x Region --y Revenue --save "%OUT%\bar.png"
call :run charts\line_chart.py            data\sample_timeseries.xlsx --x Date --y Sales --save "%OUT%\line.png"
call :run charts\scatter_plot.py          data\sample_students.xlsx --x HoursStudied --y FinalScore --trend --save "%OUT%\scatter.png"
call :run charts\correlation_heatmap.py   data\sample_students.xlsx --save "%OUT%\corr.png"

call :run regression\linear_regression.py        data\sample_students.xlsx --x HoursStudied --y FinalScore --save "%OUT%\linreg.png"
call :run classification\random_forest_classifier.py data\sample_flowers.xlsx --features SepalLength SepalWidth PetalLength PetalWidth --target Species --save "%OUT%\rfcls.png"
call :run clustering\kmeans_clustering.py        data\sample_customers.xlsx --features AnnualSpend VisitsPerMonth --k 3 --save "%OUT%\kmeans.png"

call :run time_series\decomposition.py           data\sample_timeseries.xlsx --date Date --value Sales --period 12 --save "%OUT%\decomp.png"
call :run stats\correlation_test.py              data\sample_students.xlsx --x HoursStudied --y FinalScore --save "%OUT%\corr_test.png"
call :run summarize\describe.py                  data\sample_sales.xlsx --save "%OUT%\summary.png"

echo.
echo ============================================================
echo All scripts ran successfully.
echo Charts saved to: %OUT%
echo ============================================================
endlocal
exit /b 0

:run
echo.
echo ============================================================
echo Running: python %*
echo ============================================================
python %*
if errorlevel 1 (
    echo FAILED: python %*
    exit /b 1
)
goto :eof
