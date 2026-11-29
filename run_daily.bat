@echo off
cd /d "C:\Scripts\Filter_M3u"

echo Running filter...
python filter_m3u.py

echo Uploading to GitHub...
python upload_to_github.py

echo Done.