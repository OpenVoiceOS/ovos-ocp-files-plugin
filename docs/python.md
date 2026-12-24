# Python library
<!-- agent-hint
covers: load, loads, determine_format, the format object and the exception classes
source: ovos_ocp_files_plugin/api.py, ovos_ocp_files_plugin/models.py, ovos_ocp_files_plugin/exceptions.py, ovos_ocp_files_plugin/__about__.py
generated: no
verify: python3 docs/check_examples.py
see: formats.md
-->

This page is for Python code that reads tags without OCP. The package holds the tag reader that the plugin uses.

## Example

```python
from ovos_ocp_files_plugin import load

audio = load("song.flac")
title = audio.tags.get("title")     # a list of strings, or None
seconds = audio.streaminfo.duration
covers = [picture.data for picture in audio.pictures]  # bytes
```

## Functions

| Function | Takes | Returns |
| --- | --- | --- |
| `load(f)` | A path, or a file object from `open(path, "rb")` | A format object |
| `loads(b)` | A bytes-like object | A format object |
| `determine_format(data)` | A path, a file object or bytes | A format class, or `None` |

## Format object

| Attribute | Content |
| --- | --- |
| `filepath` | The absolute path, or `None` for bytes |
| `filesize` | The size in bytes |
| `tags` | A mapping of tag names to values. The [tag table](formats.md#tags) names the fields |
| `pictures` | A list of embedded pictures. Each one has a `data` attribute |
| `streaminfo` | `duration` in seconds, `sample_rate` in Hz, `bitrate` in bits per second, `channels` and fields of the format |

For each format, `tags` accepts common names, such as `title` and `artist`.

## Errors

| Exception | When |
| --- | --- |
| `AudioMetadataException` | The base class of the three exceptions below |
| `UnsupportedFormat` | The reader does not support the format, the version or the codec |
| `FormatError` | The binary data is not valid |
| `TagError` | A Vorbis comment name holds an invalid character. For an ID3v2 frame with a bad value, the reader gives an `AudioMetadataWarning` and skips the frame |

`load` and `loads` also raise `ValueError` when the argument has the wrong type. `load` raises `FileNotFoundError` when the path does not exist. A damaged file can also raise an error of a different class.

## Version

`ovos_ocp_files_plugin.__version__` is `0.11.1`, the version of the copied reader. It is not the version of the package. For the package version, use `importlib.metadata.version("ovos-ocp-files-plugin")`.

---
[← Prev](formats.md) · [Home](index.md)
