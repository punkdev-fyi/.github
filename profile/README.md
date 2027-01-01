![punkdev-fyi: I am possibly the only one bothered by these very specific issues](banner.svg)

Small tools, each for one thing that annoyed me enough to fix it. If it annoys
you too, help yourself.

| | The very specific issue | Runs on | CI&nbsp;on&nbsp;main | Status |
|---|---|---|---|---|
| [**tfii**](https://github.com/punkdev-fyi/tfii) | The fuck is it? I know it's open, I just can't find it | macOS, Windows to follow | [![CI](https://github.com/punkdev-fyi/tfii/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/punkdev-fyi/tfii/actions/workflows/ci.yml?query=branch%3Amain) | [v0.3.2](https://github.com/punkdev-fyi/tfii/releases/latest) |
| [**JFN**](https://github.com/punkdev-fyi/JFN) | Just Fucking Navigate. Google Maps to a Wahoo ELEMNT, without making a route first | Android | [![CI](https://github.com/punkdev-fyi/JFN/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/punkdev-fyi/JFN/actions/workflows/ci.yml?query=branch%3Amain) | [v1.0.2](https://github.com/punkdev-fyi/JFN/releases/latest) |
| [**JFC**](https://github.com/punkdev-fyi/JFC) | Just Fucking Copy. Phone numbers without the spaces web forms refuse | Android | [![CI](https://github.com/punkdev-fyi/JFC/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/punkdev-fyi/JFC/actions/workflows/ci.yml?query=branch%3Amain) | No release yet |
| [**Thyme**](https://github.com/punkdev-fyi/Thyme) | A very small desktop clock with world times | Windows, macOS | [![CI](https://github.com/punkdev-fyi/Thyme/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/punkdev-fyi/Thyme/actions/workflows/ci.yml?query=branch%3Amain) | v1.0.0, build from source |
| [**the-front-buttons**](https://github.com/punkdev-fyi/the-front-buttons) | A Stream Deck XL that does what I want, without Elgato's software | macOS, Windows | [![CI](https://github.com/punkdev-fyi/the-front-buttons/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/punkdev-fyi/the-front-buttons/actions/workflows/ci.yml?query=branch%3Amain) | [v0.2.0](https://github.com/punkdev-fyi/the-front-buttons/releases/latest) |
| [**Punchline**](https://github.com/punkdev-fyi/Punchline) | One key for an unannounced webcam close-up, mid-call | Windows, macOS | [![CI](https://github.com/punkdev-fyi/Punchline/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/punkdev-fyi/Punchline/actions/workflows/ci.yml?query=branch%3Amain) | Build from source |
| [**Thymian**](https://github.com/punkdev-fyi/Thymian) | The see-through clock and weather widget a HyperOS update took away | Android | [![CI](https://github.com/punkdev-fyi/Thymian/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/punkdev-fyi/Thymian/actions/workflows/ci.yml?query=branch%3Amain) | [v1.0.5](https://github.com/punkdev-fyi/Thymian/releases/latest) |
| [**thyme-theme**](https://github.com/punkdev-fyi/thyme-theme) | The same pink, typed out by hand in every one of these | Anything that can show pink | [![CI](https://github.com/punkdev-fyi/thyme-theme/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/punkdev-fyi/thyme-theme/actions/workflows/ci.yml?query=branch%3Amain) | [v1.1.0](https://github.com/punkdev-fyi/thyme-theme/releases/latest) |

## What's expected, and what's a bug

In a distributed world it's hard to know what's expected and what is a bug. I
practise spec driven development, but that doesn't mean I always use or don't use
AI to code. It just means a spec, to me, is a contract of what the product
_should_ do. If the code does something different, it is a bug and needs fixing. I
also think that any open source code that doesn't make decisions clear doesn't
respect its contributors' time. So I endeavour to make my reasoning clear in my
projects and _big_ changes will (read: should) be documented with at the very
least an ADR.\*

\*I do however really fucking suck at writing ADRs and haven't done them yet in
these repos. I will get better at this.

## Getting up and running

I use [mise](https://mise.jdx.dev) to make getting up and running easy, and the same
every time. Once you've installed it, run this in any repo with a `mise.toml`:

```bash
mise trust
mise install
mise tasks
```

That fetches the right tools and lists everything you can run. It's optional. Each
task only calls a script, and you can run those yourself.

All MIT licensed.

With love,

[punkdev.fyi](https://punkdev.fyi) 🩷 

[Ko-fi](https://ko-fi.com/punkdev) - for if you really just fancy saying "thanks" in the currency of caffeine 
