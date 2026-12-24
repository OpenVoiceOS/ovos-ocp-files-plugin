# ovos-ocp-files-plugin
<!-- agent-hint
covers: what the plugin does, install, configuration, one Python example and the page table
source: ovos_ocp_files_plugin/plugin.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin is a stream extractor for local files. OVOS Common Play (OCP) uses it to get the title, the artist and other tags of an audio file. The plugin marks a video file as video from the file extension.

## Install

```bash
uv pip install --prerelease=allow ovos-ocp-files-plugin
```

The flag is necessary because these pages describe the prereleases. The stable release 0.13.1 registers the plugin in the old entry point group `ovos.ocp.extractor` and does not declare `ovos-plugin-manager` as a dependency.

Install the package in the environment that runs your OVOS media service. Then restart that service. The plugin reads local files and makes no network request.

## Configuration

The plugin has no settings. Add nothing to `mycroft.conf`. `ovos-plugin-manager` loads each stream extractor that is installed.

## Example

```python
from ovos_ocp_files_plugin.plugin import OCPFilesMetadataExtractor

extractor = OCPFilesMetadataExtractor()
meta = extractor.extract_stream("file:///home/user/music/song.mp3")
print(meta["title"], meta.get("artist"))
```

`title` holds the title tag of the file. If the file has no title tag, or does not open, `title` is `song.mp3`.

## Documentation

| Page | What you get there |
| --- | --- |
| [Extraction](docs/extraction.md) | The URIs that the plugin takes and the data that it returns |
| [Formats and tags](docs/formats.md) | The audio formats that it reads and the tag behind each result key |
| [Python library](docs/python.md) | The tag reader in the package, without OCP |
| [OCP plugins, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/ocp-plugins/) | This plugin next to the other stream extractors |

## Credits

The package holds a copy of [audio-metadata](https://github.com/thebigmunch/audio-metadata) by thebigmunch. The copy includes an MP4 parser. [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) defines the `OCPStreamExtractor` base class that the plugin implements.

## License

MIT. Copyright (c) 2018-2020 thebigmunch. See [LICENSE](LICENSE).
