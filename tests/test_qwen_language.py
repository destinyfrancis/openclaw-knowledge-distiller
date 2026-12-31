"""Qwen ASR language regression tests using only synthetic inputs."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from knowledge_distiller import transcriber


# Names accepted by qwen-asr 0.0.6, including the documented CLI language codes.
@pytest.mark.parametrize(
    ("language", "expected"),
    [
        (None, None),
        ("auto", None),
        (" AUTO ", None),
        ("", None),
        ("  ", None),
        ("zh", "Chinese"),
        ("yue", "Cantonese"),
        ("en", "English"),
        ("ja", "Japanese"),
        ("ko", "Korean"),
        ("ar", "Arabic"),
        ("de", "German"),
        ("fr", "French"),
        ("es", "Spanish"),
        ("pt", "Portuguese"),
        ("id", "Indonesian"),
        ("it", "Italian"),
        ("ru", "Russian"),
        ("th", "Thai"),
        ("vi", "Vietnamese"),
        ("tr", "Turkish"),
        ("hi", "Hindi"),
        ("ms", "Malay"),
        ("nl", "Dutch"),
        ("sv", "Swedish"),
        ("da", "Danish"),
        ("fi", "Finnish"),
        ("pl", "Polish"),
        ("cs", "Czech"),
        ("fil", "Filipino"),
        ("fa", "Persian"),
        ("el", "Greek"),
        ("ro", "Romanian"),
        ("hu", "Hungarian"),
        ("mk", "Macedonian"),
        (" YUE ", "Cantonese"),
        ("Chinese", "Chinese"),
        ("cHINese", "cHINese"),
        # Unknown values still reach the SDK for validation.
        ("xxx", "xxx"),
    ],
)
@pytest.mark.parametrize("duration", [15.0, 90.0])
def test_qwen_forwards_language_to_sdk(monkeypatch, duration, language, expected):
    model = Mock()
    model.transcribe.return_value = [SimpleNamespace(text=" transcript ")]
    fake_asr = SimpleNamespace(
        Qwen3ASRModel=SimpleNamespace(from_pretrained=Mock(return_value=model))
    )
    monkeypatch.setitem(sys.modules, "qwen_asr", fake_asr)
    monkeypatch.setattr("shutil.which", lambda executable: executable)
    monkeypatch.setattr(transcriber, "_get_audio_duration", lambda path: duration)
    monkeypatch.setattr(transcriber, "_extract_chunk", Mock())

    result = transcriber.transcribe(Path("synthetic.wav"), language=language)

    expected_calls = 1 if duration <= 60.0 else 2
    assert result == "\n".join(["transcript"] * expected_calls)
    assert model.transcribe.call_count == expected_calls
    assert all(call.kwargs["language"] == expected for call in model.transcribe.call_args_list)


def test_whisper_language_is_unchanged(monkeypatch):
    whisper = Mock(return_value="transcript")
    monkeypatch.setattr(transcriber, "_transcribe_mlx_whisper", whisper)

    audio = Path("synthetic.wav")
    result = transcriber.transcribe(audio, backend="mlx-whisper", model_size="small", language="zh")

    assert result == "transcript"
    whisper.assert_called_once_with(audio, "zh", "small", None)
