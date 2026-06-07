@echo off
set PYTHONPATH=src
"C:\Users\Rohit\AppData\Local\Programs\Python\Python314\python.exe" -m py_compile src\code_review_agent\cli.py src\code_review_agent\reviewer.py tests\test_reviewer.py
if errorlevel 1 exit /b 1
"C:\Users\Rohit\AppData\Local\Programs\Python\Python314\python.exe" -m pytest -q tests
