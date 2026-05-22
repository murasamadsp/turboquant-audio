"""TurboQuant-style audio compression research prototype."""

from .codec import CodecConfig, EncodedAudio, decode_audio, encode_audio

__all__ = [
    "CodecConfig",
    "EncodedAudio",
    "decode_audio",
    "encode_audio",
]
