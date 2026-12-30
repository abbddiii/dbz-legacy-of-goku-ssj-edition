$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot/vendor/postboy-advance"
.venv/Scripts/python.exe -m pytest -q tests/unit/test_bps.py tests/unit/test_map_slots.py tests/unit/test_map_resize.py tests/unit/test_map_collision.py tests/unit/test_map_transition_create.py tests/unit/test_map_placements.py tests/unit/test_map_enemy_model.py tests/unit/test_sprite_import.py tests/unit/test_script_vm.py
if ($LASTEXITCODE) { throw "SDK tests failed" }
.venv/Scripts/python.exe ../../tools/smoke.py
if ($LASTEXITCODE) { throw "Fixture failed" }
