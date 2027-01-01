#!/bin/sh
# 저장소 첫 폴더에서: 다른 언어 화면을 다시 만들고 판 번호를 붙인다
set -e
python3 build/stamp.py off; ln -sf build/tr tr; ln -sf build/units.py units.py
python3 build/i18n.py; rm -rf tr units.py build/__pycache__ __pycache__; python3 build/stamp.py
