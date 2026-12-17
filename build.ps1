# Windows exe 만들기: pip install -r requirements.txt pyinstaller 후 실행
$D = $PSScriptRoot
pyinstaller --noconfirm --windowed --onedir --name PC상태펫 --icon "$D\icon.ico" --version-file "$D\version_info.txt" `
  --add-data "$D\sprites;sprites" --add-data "$D\ui;ui" --add-data "$D\fonts;fonts" --add-data "$D\icon.ico;." `
  --distpath "$D\dist" --workpath "$D\build" --specpath "$D\build" "$D\app.py"
