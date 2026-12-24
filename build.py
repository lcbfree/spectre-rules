"""Build a Spectre proxy allowlist from selected v2fly data files."""
import re
import sys
from pathlib import Path

data = Path(sys.argv[1]) / 'data'
groups = 'openai anthropic twitter google google-deepmind youtube github github-copilot'.split()
core = set('openai.com chatgpt.com oaistatic.com oaiusercontent.com google.com gstatic.com googleapis.com googleusercontent.com youtube.com googlevideo.com ytimg.com twitter.com x.com twimg.com github.com claude.ai'.split())
google = set('g.co goo.gl goog.gl gmail.com googlemail.com googledrive.com googlemaps.com googlephotos.com googleapps.com googleusercontent.com googleapis.com gstatic.com ggpht.com gvt1.com gvt2.com google.net google.org google.dev googlezip.net googleweblight.com translate.goog'.split())
skip = set('github.io appspot.com cloudfront.net cloudflare.com azure.com amazonaws.com livekit.cloud host.livekit.cloud turn.livekit.cloud fastly.net pages.dev windows.net google-analytics.com'.split())
domains = set()
for group in groups:
    before = len(domains)
    for line in (data / group).read_text().splitlines():
        fields = line.partition('#')[0].lower().split()
        if not fields or {'@cn','@ads','@telemetry'} & set(fields):
            continue
        d = fields[0].removeprefix('full:').removeprefix('domain:')
        if not re.fullmatch(r'(?:[a-z0-9][a-z0-9-]{0,62}\.)+[a-z]{2,24}', d):
            continue
        if d.endswith('.cn') or d in skip or len(d)>253:
            continue
        if group == 'google' and d not in google and not d.startswith('google.'):
            continue
        domains.add(d)
    if len(domains)==before:
        raise ValueError(group)
if core - domains:
    raise ValueError(core - domains)
domains.update('auth0.openai.com chatgpt.livekit.cloud goo.gl goog.gl translate.goog'.split())
def parents(d):
    parts = d.split('.')
    return {'.'.join(parts[i:]) for i in range(1,len(parts))}
rules = {d for d in domains if not parents(d) & domains}
if not 100 < len(rules) < 950:
    raise ValueError(len(rules))
def proxy(d):
    return bool(({d} | parents(d)) & rules)
for d in 'api.openai.com chatgpt.com gemini.google.com accounts.google.com www.youtube.com i.ytimg.com video.twimg.com x.com youtu.be api.github.com claude.ai'.split():
    if not proxy(d): raise ValueError(d)
for d in 'douyin.com v.douyinvod.com iesdouyin.com snssdk.com douyinpic.com byteimg.com weixin.qq.com taobao.com bilibili.com baidu.com example.com google.cn apple.com icloud.com raw.example.org'.split():
    if proxy(d): raise ValueError(d)
out = Path('spectre.conf')
if out.exists() and abs(len(rules)-out.read_text().count(',PROXY')) > 40:
    raise ValueError('Large change requires review')
out.write_text('[Rule]\n' + ''.join(f'DOMAIN-SUFFIX,{d},PROXY\n' for d in sorted(rules)) + 'FINAL,DIRECT\n')
print(len(rules), 'proxy rules, default DIRECT')
