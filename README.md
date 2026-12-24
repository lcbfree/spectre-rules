# Spectre rules

Use the raw spectre.conf URL in Spectre Rule mode. Only matching domain suffixes use PROXY. All other destinations use DIRECT, including unknown domains. This is a service allowlist, not per-app routing. Shared domains can affect multiple apps. Unlisted dependencies may connect directly.

Selected OpenAI, X, Google, Gemini, YouTube, Claude and GitHub entries come from [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community) under the included MIT license. The generator skips regular expressions, general includes, single-label entries, .cn domains and entries marked @cn, @ads or @telemetry. It treats full hosts as suffixes, filters Google properties and excludes several shared hosts.

GitHub Actions checks upstream daily at 20:23 UTC and on manual dispatch. A failed check preserves the last published file. The phone must fetch the URL to receive changes. Check Actions periodically as GitHub can disable scheduled workflows on inactive public repositories.

Run locally with Python 3.9+ and a checkout of the upstream data repository.

    python3 build.py /path/to/domain-list-community
