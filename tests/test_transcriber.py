"""Regression tests for Qwen model loading; no real model or audio required."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from knowledge_distiller import transcriber


@pytest.mark.parametrize(
    ("duration", "expected_calls"), [(15.0, 1), (60.0, 1), (None, 1), (90.0, 2)]
)
def test_qwen_loads_one_model_per_transcription(monkeypatch, duration, expected_calls):
    model = Mock()
    model.transcribe.return_value = [SimpleNamespace(text=" transcript ")]
    load_model = Mock(return_value=model)
    fake_asr = SimpleNamespace(Qwen3ASRModel=SimpleNamespace(from_pretrained=load_model))
    monkeypatch.setitem(sys.modules, "qwen_asr", fake_asr)
    monkeypatch.setattr("shutil.which", lambda executable: executable)
    monkeypatch.setattr(transcriber, "_get_audio_duration", lambda path: duration)
    extract = Mock()
    monkeypatch.setattr(transcriber, "_extract_chunk", extract)

    audio = Path("example.wav")
    result = transcriber.transcribe(audio, language="English", model_size="0.6b")

    assert result == "\n".join(["transcript"] * expected_calls)
    load_model.assert_called_once_with(transcriber.QWEN3_MODELS["0.6b"])
    assert model.transcribe.call_count == expected_calls
    if expected_calls == 1:
        extract.assert_not_called()
        model.transcribe.assert_called_once_with(audio=str(audio), language="English", context="")
    else:
        assert extract.call_count == expected_calls
