"""Which outside files a Voice PE release needs, and where this fork keeps its copies."""
import re

FORK = "TCS-UK/home-assistant-voice-pe"
MODELS_FORK = "TCS-UK/micro-wake-word-models"
SITE = "https://tcs-uk.github.io/home-assistant-voice-pe"
OFFICIAL_SITE = "https://firmware.esphome.io/home-assistant-voice-pe/home-assistant-voice"

_MODEL = re.compile(r"^( +- model: )(\S+)$", re.M)
_VAD = re.compile(r"^  vad: *$", re.M)
_BINARY = re.compile(r"^( +url: )(https://\S+\.bin)$", re.M)
_ASSET = re.compile(r"https://github\.com/([^/]+/[^/]+)/(?:releases/download|raw)/(.+)")


def _model_url(name):
    """A bare name such as hey_jarvis means a model from the models repository."""
    return name if "/" in name else f"https://github.com/{MODELS_FORK}/raw/main/models/v2/{name}.json"


def copy_path(url):
    match = _ASSET.fullmatch(url)
    if not match or ".." in url:
        raise SystemExit(f"::error::Don't know how to keep a copy of {url}")
    return f"{match[1]}/{match[2]}"


def outside_files(yaml):
    """URLs of the models and audio chip firmware that a release's YAML loads."""
    urls = [_model_url(name) for _, name in _MODEL.findall(yaml)]
    urls += [url for _, url in _BINARY.findall(yaml)]
    if _VAD.search(yaml):
        urls.append(_model_url("vad"))
    return urls


def use_copies(yaml):
    """Point the YAML at this fork's copies. The audio chip firmware option only takes a URL."""
    raw = f"https://github.com/{FORK}/raw/alexa/upstream/files/"
    yaml = _MODEL.sub(lambda m: f"{m[1]}fork-files/{copy_path(_model_url(m[2]))}", yaml)
    yaml = _BINARY.sub(lambda m: m[1] + raw + copy_path(m[2]), yaml)
    return _VAD.sub(f"  vad:\n    model: fork-files/{copy_path(_model_url('vad'))}", yaml)
