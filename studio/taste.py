"""Local read-only projection of the curation catalog and coverage notes."""
import json
import re
from pathlib import Path


def library(root: Path):
    tracks, paths, coverage = [], {}, []
    catalog = root / 'cases/prompts_catalog.json'
    checklist = root / 'lab/coverage-checklist.md'
    if catalog.is_file():
        for code, channel in json.loads(catalog.read_text()).get('channels', {}).items():
            for t in channel.get('tracks', []):
                key = t['id']
                if not re.fullmatch('[A-Z0-9]+', key):
                    continue
                path = (root / t.get('audio', '')).resolve()
                if (root / 'jazz' in path.parents and path.is_file()
                        and path.suffix.lower() in {'.m4a', '.mp3', '.wav', '.flac'}):
                    paths[key] = path
                tracks.append(dict({k: t.get(k) for k in ('id','note','prompt','bpm','subgenre')},
                                   group={'channel_A_urban_nocturnal_jazz':'都市夜色','channel_B_ayacata_desert_soul':'沙漠灵魂'}.get(code, code), playable=key in paths))
    if checklist.is_file():
        for line in checklist.read_text().splitlines():
            parts = [s.strip().replace('**','').replace(chr(96),'') for s in line.strip('|').split('|')]
            if len(parts) < 5 or not re.fullmatch('[GL][0-9]{2}', parts[0]):
                continue
            key, name, _, status, source = parts[:5]
            if key in ('L09', 'G16') and '未探索' in status and (
                    root/'jazz/exp005_seed15/P4_jazz_hop_flute_piano.mp3').is_file():
                status, source = '已生成 · 偏好待确认', 'EXP-005-P4'
            elif '未探索' in status:
                status = '清单未记录试听'
            coverage.append(dict(id=key, name=name, status=status, source=source))
    return dict(tracks=tracks, coverage=coverage), paths
