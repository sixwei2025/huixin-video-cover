#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""汇芯视频封面工坊默认入口（v5.0 Google Flow 双模式引擎，兼容 v4 --demo）。袁六伟 · 台州汇芯。"""
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

if "--demo" in sys.argv[1:]:
    from render_cover_v4 import main
else:
    from render_cover_v5 import main

if __name__ == "__main__":
    main()
