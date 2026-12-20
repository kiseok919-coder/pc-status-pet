# Windows exe 만들기: pip install -r requirements.txt pyinstaller 후 실행
#   .\build.ps1            일반 판 (dist\PC상태펫)
#   .\build.ps1 -Offline   기관용 판 (dist_offline\PC상태펫): 인터넷 접속 없음, 자동 업데이트 모듈 제외
# 공식 판은 PyInstaller 부트로더를 소스에서 직접 빌드해 씁니다(미리 빌드된 부트로더는 백신 머신러닝 오탐이 잦음).
param([switch]$Offline)
$D = $PSScriptRoot
$extra = @(); $vf = "$D\version_info.txt"; $dist = "$D\dist"
if ($Offline) {
  $extra = @('--add-data', "$D\offline\org.flag;.", '--exclude-module', 'updater')
  $vf = "$D\offline\version_info_offline.txt"; $dist = "$D\dist_offline"
}
pyinstaller --noconfirm --windowed --onedir --name PC상태펫 --icon "$D\icon.ico" --version-file $vf `
  --add-data "$D\sprites;sprites" --add-data "$D\ui;ui" --add-data "$D\fonts;fonts" --add-data "$D\icon.ico;." @extra `
  --distpath $dist --workpath "$D\build" --specpath "$D\build" "$D\app.py"
