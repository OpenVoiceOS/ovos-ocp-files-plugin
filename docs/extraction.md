# Extraction
<!-- agent-hint
covers: the URIs that the plugin accepts, the result dict, video extensions and limits
source: ovos_ocp_files_plugin/plugin.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: formats.md
-->

This page tells you which URIs the plugin takes and what it returns. Read it to write a skill or a player that sends local files to OCP.

## Example

```python
from ovos_ocp_files_plugin.plugin import OCPFilesMetadataExtractor

meta = OCPFilesMetadataExtractor.extract_metadata("/home/user/videos/clip.mkv")
print(meta["playback"].name)  # VIDEO
```

The plugin does not open a video file. The extension alone gives the result.

## How a URI gets to the plugin

The package registers `OCPFilesMetadataExtractor` as `ovos-ocp-files-plugin` in the `opm.ocp.extractor` entry point group. The stream handler of `ovos-plugin-manager` then uses it in two steps.

1. A URI that starts with `file//` goes to this plugin, because `file` is its stream extractor id. The plugin removes `file//`.
2. The handler asks each extractor in turn if it accepts the URI. The first extractor that accepts it gives the result.

`validate_uri` answers that question:

| URI | `validate_uri` returns `True` |
| --- | --- |
| `file:///home/user/music/song.mp3` | always |
| `/home/user/music/song.mp3` | when the file exists |
| `~/music/song.mp3` | when the file exists |
| `file///home/user/music/song.mp3` | when the file exists |

## Result

`extract_stream(uri, video=True)` returns a dict. The `video` argument has no effect. The static method `extract_metadata(uri)` builds the dict.

| Key | Value |
| --- | --- |
| `uri` | The URI. `extract_stream` removes the `file//` prefix first |
| `title` | The title tag, or else the last part of the URI |
| `playback` | `PlaybackType.VIDEO` or `PlaybackType.AUDIO` |
| `status` | `TrackState.DISAMBIGUATION` |
| `album` | The album tag |
| `artist` | The artist tag, or else the composer tag |
| `date` | The date tag |
| `duration` | The text of the length tag |
| `genre` | The genre tag |

The first four keys are always present. Each other key is present only when the file has the tag. [Formats and tags](formats.md) names the tags.

## Video files

A URI with one of these extensions gets `PlaybackType.VIDEO`:

`3g2` `3gp` `3gpp` `asf` `avi` `flv` `m2ts` `mkv` `mov` `mp4` `mpeg` `mpg` `mts` `ogm` `ogv` `qt` `rm` `vob` `webm` `wmv`

The match is case-sensitive. Each other URI gets `PlaybackType.AUDIO`. This includes `.m4v` files and names in capital letters, such as `CLIP.MKV`.

## How the plugin opens an audio file

The plugin removes `file://`, changes each `%20` into a space and expands `~`. It then reads the file. These changes do not go into the `uri` key.

A file can be absent, damaged or of a format that the reader does not support. The plugin then raises no error. The dict holds `uri`, `title`, `playback` and `status`.

## Limits

- The result has no `image` key. The plugin does not return cover art.
- The plugin does not compute the duration from the audio data. It copies the length tag.
- The plugin decodes only `%20`. A path with a different percent escape does not open.

---
[← Prev](index.md) · [Home](index.md) · [Next →](formats.md)
