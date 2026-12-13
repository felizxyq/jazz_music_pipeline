"""Render private, level-matched blind copies once, without modifying the inputs."""
import hashlib
import json
import secrets
import subprocess
import sys
from pathlib import Path


def render(src, dst):
    cmd = ['ffmpeg', '-nostdin', '-hide_banner', '-n', '-i', str(src), '-vn']
    base = 'loudnorm=I=-16:TP=-1.5:LRA=11'
    measure = subprocess.run(cmd + ['-af', base+':print_format=json', '-f','null','-'],
                             check=True, capture_output=True, text=True).stderr
    stats = json.loads(measure[measure.rindex('{'):measure.rindex('}')+1])
    params = ':'.join('measured_'+key+'='+stats['input_'+key.lower()]
                      for key in ('I','TP','LRA','thresh'))
    effect = base+':'+params+':offset='+stats['target_offset']+':linear=true'
    subprocess.run(cmd+['-loglevel','error','-af',effect,'-ar','44100','-ac','2',
                        '-map_metadata','-1','-b:a','192k',str(dst)],check=True)


def prepare(directory, *inputs):
    if len(inputs) not in (2,3):
        raise ValueError('expected two or three tracks')
    directory.mkdir(parents=True,exist_ok=False)
    sources = list(inputs)
    secrets.SystemRandom().shuffle(sources)
    mapping = {}
    for label, src in zip('ABC',sources):
        render(src, directory/(label+'.mp3'))
        mapping[label] = dict(file=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest())
    with (directory/'key.json').open('x') as f:
        json.dump(mapping,f)


if __name__ == '__main__':
    prepare(*map(Path,sys.argv[1:]))
