# -*- coding: utf-8 -*-
"""模型配置与运行留痕存储。

设计要点：
  1. **API Key 永不入库。** 配置文件写在 %APPDATA%\\ConstructionHarness\\model.json，
     位于仓库之外，git 不会看见它；仓库源码里的 DEFAULT_MODEL 只带非敏感默认值
     （名称 / URL / 思考档位），key 字段留空。
  2. 读取顺序：环境变量 DSHA_MODEL_KEY > 配置文件 > 内置默认值。
  3. 运行留痕 RunRecord 落在 %APPDATA%\\ConstructionHarness\\runs\\，字段与
     chapters/report_agent.md §6.2 约定的 RunRecord 对齐：
     模型 ID、提示词哈希、输入来源、起止时间、Token、错误。
"""
import io
import json
import os
import re
import tempfile
import threading
import time

APP_DIR_NAME = 'ConstructionHarness'

# 内置默认值：不含任何密钥
DEFAULT_MODEL = {
    'name': 'DeepSeek-V4.1-Flash',
    'key': '',
    'url': 'https://agi.tongji.edu.cn/v1',
    'reasoning_effort': 'medium',      # none / low / medium / high，对应上游 reasoning_effort
    'context_budget': 120000,          # 打包进上下文的字符预算
    'max_output': 8192,                # 对应上游 max_tokens
    'image_recognition': True,
    'text_recognition': True,
}

# 思考模式可选值（上游 vLLM 的 reasoning_effort）
EFFORT_LEVELS = ('none', 'low', 'medium', 'high')

_STORE_LOCK = threading.Lock()


def app_dir():
    """返回 %APPDATA%\\ConstructionHarness（失败退到系统临时目录）。"""
    base = os.environ.get('APPDATA') or os.environ.get('LOCALAPPDATA')
    if not base:
        base = tempfile.gettempdir()
    path = os.path.join(base, APP_DIR_NAME)
    try:
        os.makedirs(path, exist_ok=True)
        return path
    except Exception:
        fallback = os.path.join(tempfile.gettempdir(), APP_DIR_NAME)
        try:
            os.makedirs(fallback, exist_ok=True)
        except Exception:
            pass
        return fallback


def model_path():
    return os.path.join(app_dir(), 'model.json')


def upload_dir():
    """上传文件目录（仓库之外）。"""
    path = os.path.join(app_dir(), 'uploads')
    try:
        os.makedirs(path, exist_ok=True)
    except Exception:
        pass
    return path


def run_dir():
    """运行留痕目录（仓库之外，不污染 git 工作区）。"""
    path = os.path.join(app_dir(), 'runs')
    try:
        os.makedirs(path, exist_ok=True)
    except Exception:
        pass
    return path


def _coerce(cfg):
    """把任意输入收敛成合法配置（字段白名单 + 类型修正）。"""
    out = dict(DEFAULT_MODEL)
    if not isinstance(cfg, dict):
        return out
    src = cfg.get('model') if isinstance(cfg.get('model'), dict) else cfg
    for key in ('name', 'url'):
        val = src.get(key)
        if isinstance(val, str) and val.strip():
            out[key] = val.strip()
    key = src.get('key')
    if isinstance(key, str):
        out['key'] = key.strip()
    effort = src.get('reasoning_effort')
    if isinstance(effort, str) and effort.strip().lower() in EFFORT_LEVELS:
        out['reasoning_effort'] = effort.strip().lower()
    for key, lo, hi in (('context_budget', 1000, 4000000), ('max_output', 256, 131072)):
        val = src.get(key)
        try:
            num = int(val)
        except (TypeError, ValueError):
            continue
        out[key] = max(lo, min(hi, num))
    for key in ('image_recognition', 'text_recognition', 'vision'):
        if key in src:
            out[key] = bool(src.get(key))
    return out


def load_model():
    """读取模型配置；环境变量 DSHA_MODEL_KEY 优先覆盖 key。"""
    cfg = dict(DEFAULT_MODEL)
    path = model_path()
    try:
        if os.path.isfile(path):
            with io.open(path, 'r', encoding='utf-8') as f:
                cfg = _coerce(json.load(f))
    except Exception:
        pass
    env_key = os.environ.get('DSHA_MODEL_KEY')
    if env_key:
        cfg['key'] = env_key.strip()
    return cfg


def save_model(cfg):
    """保存模型配置到 %APPDATA%；返回落盘后的配置。"""
    clean = _coerce(cfg)
    path = model_path()
    with _STORE_LOCK:
        try:
            with io.open(path, 'w', encoding='utf-8') as f:
                json.dump(clean, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    return clean


def mask_key(key):
    """给前端看的打码形式：保留头尾各 4 位。"""
    key = key or ''
    if not key:
        return ''
    if len(key) <= 12:
        return '*' * len(key)
    return key[:4] + '*' * (len(key) - 8) + key[-4:]


def public_model(cfg=None):
    """返回给前端的配置：key 打码，并带上 key 是否已配置。"""
    cfg = _coerce(cfg if cfg is not None else load_model())
    out = dict(cfg)
    out['key_masked'] = mask_key(cfg.get('key'))
    out['has_key'] = bool(cfg.get('key'))
    out['key'] = ''
    out['effort_levels'] = list(EFFORT_LEVELS)
    return out


# --------------------------------------------------------------------------
# 运行留痕 RunRecord
# --------------------------------------------------------------------------

# 绝对路径与密钥片段在落盘前必须抹掉
_SECRET_RE = re.compile(r'(sk-[A-Za-z0-9_\-]{6,})')
_ABSPATH_RE = re.compile(r'[A-Za-z]:\\[^"\'\s]{2,}')


def scrub(text, limit=4000):
    """剔除密钥与绝对路径，并截断长度。"""
    if text is None:
        return ''
    text = str(text)
    text = _SECRET_RE.sub('[REDACTED]', text)
    text = _ABSPATH_RE.sub('[PATH]', text)
    if len(text) > limit:
        text = text[:limit] + '…'
    return text


def new_run_id():
    """生成 RUN-YYYYMMDD-NNN 形式的运行编号。"""
    now = time.localtime()
    return 'RUN-%s-%03d' % (time.strftime('%Y%m%d', now), now.tm_sec % 1000)


def write_run_record(record):
    """把运行记录写入 %APPDATA%\\ConstructionHarness\\runs\\；返回文件路径。"""
    path = os.path.join(run_dir(), '%s.json' % (record.get('run_id') or new_run_id()))
    try:
        with _STORE_LOCK:
            with io.open(path, 'w', encoding='utf-8') as f:
                json.dump(record, f, ensure_ascii=False, indent=2)
    except Exception:
        return None
    return path


def list_run_records(limit=50):
    """列出最近的运行记录（新的在前）。"""
    out = []
    d = run_dir()
    try:
        names = [n for n in os.listdir(d) if n.lower().endswith('.json')]
    except Exception:
        return out
    for name in sorted(names, reverse=True)[:limit]:
        try:
            with io.open(os.path.join(d, name), 'r', encoding='utf-8') as f:
                out.append(json.load(f))
        except Exception:
            continue
    return out
