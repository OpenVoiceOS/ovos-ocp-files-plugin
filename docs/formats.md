# Formats and tags
<!-- agent-hint
covers: the audio formats that the reader detects and the tag behind each result key
source: ovos_ocp_files_plugin/api.py, ovos_ocp_files_plugin/plugin.py, ovos_ocp_files_plugin/formats/
generated: no
verify: python3 docs/check_examples.py
see: extraction.md
-->

This page tells you which audio files give tags and which tag fills each result key. Read it when a title or an artist is absent from a result.

## Formats

The reader finds the format from the content of the file, not from the file name.

| Format | The file must have | Tags that the reader uses |
| --- | --- | --- |
| MP3 and other MPEG audio | MPEG audio frames, with or without an ID3v2 header | ID3v2. ID3v1 when the file has no ID3v2 tag |
| FLAC | The `fLaC` signature | Vorbis comments. It ignores an ID3v2 header |
| Ogg Vorbis | An Ogg page with a Vorbis header | Vorbis comments |
| Ogg Opus | An Ogg page with an `OpusHead` header | Vorbis comments |
| WAVE | A `RIFF` header of type `WAVE` | An ID3v2 chunk. The RIFF INFO list when there is no ID3v2 chunk |
| MP4 | An `ftyp` brand that starts with `dash`, `m4a`, `m4b`, `m4v` or `mp4` | MP4 atoms |

Two rules apply to MP4 files:

- The audio codec must be AAC (`mp4a`), ALAC (`alac`) or AC-3 (`ac-3`). A different codec gives no tags.
- A file with a different brand, such as `isom`, does not pass the MP4 check.

The plugin treats a `.mp4` file as video and does not read its tags. See [video files](extraction.md#video-files).

## Tags

| Result key | ID3v2.2 | ID3v2.3 | ID3v2.4 | Vorbis comment | MP4 atom | RIFF INFO | ID3v1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `title` | `TT2` | `TIT2` | `TIT2` | `title` | `©nam` | `INAM` | title |
| `album` | `TAL` | `TALB` | `TALB` | `album` | `©alb` | `IPRD` | album |
| `artist` | `TP1` | `TPE1` | `TPE1` | `artist` | `©ART` | `IART` | artist |
| `artist`, when there is no artist tag | `TCM` | `TCOM` | `TCOM` | `composer` | `©wrt` | none | none |
| `date` | `TYE` | `TYER` | `TDRC` | `date` | `©day` | `ICRD` | none |
| `duration` | `TLE` | `TLEN` | `TLEN` | `audiolength` | none | none | none |
| `genre` | `TCO` | `TCON` | `TCON` | `genre` | `©gen` | `IGNR` | genre |

Vorbis comment names are not case-sensitive. When a tag has more than one value, the plugin uses the first one.

The reader ignores an ID3v2 date or length that it cannot parse, and the result key is then absent. The `TDRC` frame must hold a full date, such as `2004-05-06`. A year alone, or a year and a month, gives no `date`. The `TYE` and `TYER` frames must hold four digits. The `TLE` and `TLEN` frames must hold only digits.

---
[← Prev](extraction.md) · [Home](index.md) · [Next →](python.md)
