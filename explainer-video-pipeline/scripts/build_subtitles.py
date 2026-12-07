"""Generate 1- or balanced 2-line ASS/SRT from a verified timeline, measuring the real font.

v3 upgrades (Option A — Natural Breath Subtitles):
 - Defaults aligned to Fixed Rule #6: 88px bold BorderStyle=1, MarginV=290, MarginL/R=40,
   Outline=5.6, Shadow=2.4, `--max-lines 2` (<= ~11 CJK chars stays crisp 1-line; 12–20+ chars
   auto-wraps into 2 visually balanced lines via ASS `\\N` without tearing keywords or ASCII/number tokens).
 - Pure white primary + amber-gold keyword highlights (`--keywords-json` / `--keywords`), zero black box.
 - Native `--fade-ms 30,20` and `--overwrite` support so zero post-hoc regex patching is needed
   and `metrics.json` `ass_sha256` always matches the final burned ASS file.
 - 100% backward-compatible with `--max-lines 1 --size 108 --min-size 98` and existing API callers.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import sys

from media_common import load_timeline, measure_cjk_display_width, sha256

try:
    from PIL import ImageFont
except ModuleNotFoundError:
    class _FallbackFont:
        def __init__(self, size: int):
            self.size = size

        def getlength(self, text: str) -> float:
            return round(measure_cjk_display_width(text) * self.size, 1)

    class ImageFont:  # type: ignore
        @staticmethod
        def truetype(_font_path: str, size: int):
            return _FallbackFont(size)


TRAILING_PUNCT = set('，。、：；！？）】》”’%,.!?:;)]}')
OPENING_PUNCT = set('（【《“‘([{')
PAUSE_PUNCT = set('，、：；—,:;·')


def timestamp(seconds, ass=False):
    scale = 100 if ass else 1000
    units = round(seconds * scale)
    hours, units = divmod(units, 3600 * scale)
    minutes, units = divmod(units, 60 * scale)
    seconds, fraction = divmod(units, scale)
    if ass:
        return f'{hours}:{minutes:02}:{seconds:02}.{fraction:02}'
    return f'{hours:02}:{minutes:02}:{seconds:02},{fraction:03}'


def load_keywords(args) -> list[str]:
    kws: list[str] = []
    if args.keywords:
        kws.extend(k.strip() for k in args.keywords.split(',') if k.strip())
    if args.keywords_json and args.keywords_json.is_file():
        data = json.loads(args.keywords_json.read_text(encoding='utf-8'))
        if isinstance(data, list):
            kws.extend(str(k).strip() for k in data if str(k).strip())
        elif isinstance(data, dict) and isinstance(data.get('goldKeywords'), list):
            kws.extend(str(k).strip() for k in data['goldKeywords'] if str(k).strip())
    # Deduplicate longest-first so compound keywords match before shorter substrings
    return sorted(set(kws), key=len, reverse=True)


def tokenize_for_wrap(text: str, keywords: list[str] | None = None) -> list[str]:
    """Split text into atomic tokens so ASCII/number groups and highlighted keywords never split mid-token."""
    parts = []
    if keywords:
        # Keep short/medium keywords atomic (skip overly long phrases that would prevent balanced wrapping)
        short_kws = [re.escape(k) for k in keywords if 2 <= len(k) <= 8]
        if short_kws:
            parts.append('|'.join(short_kws))
    parts.append(r'[A-Za-z0-9]+(?:[.\-_/][A-Za-z0-9]+)*(?:%|万|亿|倍|页|天|年)?')
    parts.append(r'\s+')
    parts.append(r'.')
    token_re = re.compile('|'.join(parts))
    return token_re.findall(text)


def split_balanced_two_lines(
    text: str,
    font,
    max_width: float,
    keywords: list[str] | None = None,
) -> tuple[str, str] | None:
    """Split text into 2 visually balanced lines that both fit within max_width."""
    tokens = tokenize_for_wrap(text, keywords)
    if len(tokens) < 2:
        return None

    best_pair: tuple[str, str] | None = None
    best_score = float('inf')

    for i in range(1, len(tokens)):
        raw_left = ''.join(tokens[:i])
        raw_right = ''.join(tokens[i:])
        left = raw_left.rstrip()
        right = raw_right.lstrip()
        if not left or not right:
            continue
        if right[0] in TRAILING_PUNCT or left[-1] in OPENING_PUNCT:
            continue

        w1 = font.getlength(left)
        w2 = font.getlength(right)
        if w1 > max_width or w2 > max_width:
            continue

        # Prefer visually balanced lines; reward natural punctuation/whitespace breaks
        score = abs(w1 - w2) + 0.15 * max(w1, w2)
        if left[-1] in PAUSE_PUNCT or raw_left != left or raw_right != right:
            score -= 0.30 * max_width
        # Mild preference for slightly fuller top line vs dangling 1-2 char widow on line 2
        if w2 < 0.32 * w1:
            score += 0.35 * max_width

        if score < best_score:
            best_score = score
            best_pair = (left, right)

    return best_pair


def layout_subtitle_lines(
    text: str,
    fonts: dict[int, object],
    size: int,
    min_size: int,
    available: float,
    max_lines: int,
    keywords: list[str] | None = None,
) -> tuple[list[str], int, float]:
    """Return (lines, chosen_font_size, max_line_width) or raise ValueError if text overflows."""
    if fonts[size].getlength(text) <= available:
        return [text], size, fonts[size].getlength(text)

    if max_lines <= 1:
        cur = size - 1
        while cur >= min_size and fonts[cur].getlength(text) > available:
            cur -= 1
        if cur >= min_size:
            return [text], cur, fonts[cur].getlength(text)
        raise ValueError(f'Subtitle is too wide for single line: split it at a verified semantic boundary: {text}')

    # Pass 1: keep all highlighted keywords & number+unit tokens intact across [size..min_size]
    for cur in range(size, min_size - 1, -1):
        pair = split_balanced_two_lines(text, fonts[cur], available, keywords=keywords)
        if pair is not None:
            left, right = pair
            return [left, right], cur, max(fonts[cur].getlength(left), fonts[cur].getlength(right))

    # Pass 2: fallback without keyword atomicity only if a long keyword blocked all valid breaks
    if keywords:
        for cur in range(size, min_size - 1, -1):
            pair = split_balanced_two_lines(text, fonts[cur], available, keywords=None)
            if pair is not None:
                left, right = pair
                return [left, right], cur, max(fonts[cur].getlength(left), fonts[cur].getlength(right))

    raise ValueError(f'Subtitle is too wide even for {max_lines} lines: split it at a real breath boundary: {text}')


def build(args):
    timeline = load_timeline(args.timeline)
    if not args.font.is_file():
        raise ValueError('Provide an installed, licensed Chinese font file with --font.')
    if any(char in args.font_name for char in ',\r\n') or not args.font_name.strip():
        raise ValueError('font-name must be a valid single ASS field.')
    if args.margin < 0 or args.bottom < 0 or args.bottom >= timeline['height']:
        raise ValueError('Invalid subtitle margins.')
    if args.max_lines not in (1, 2):
        raise ValueError('--max-lines must be 1 or 2.')
    available = timeline['width'] - 2 * args.margin
    if available <= 0 or not 0 < args.min_size <= args.size:
        raise ValueError('Invalid font sizes or horizontal margins.')
    output = args.out.resolve()
    if output.exists():
        if args.overwrite:
            shutil.rmtree(output)
        else:
            raise ValueError('Choose a fresh --out directory to preserve earlier subtitles (or pass --overwrite).')

    fonts = {size: ImageFont.truetype(str(args.font), size)
             for size in range(args.min_size, args.size + 1)}

    keywords = load_keywords(args)
    kw_pattern = re.compile('|'.join(re.escape(kw) for kw in keywords)) if keywords else None
    hl_color = args.highlight_color
    fade_tag = ''
    if args.fade_ms:
        parts = [p.strip() for p in args.fade_ms.split(',')]
        if len(parts) == 2 and all(p.isdigit() for p in parts):
            fade_tag = f'{{\\fad({parts[0]},{parts[1]})}}'

    body, srt, metrics = [], [], []
    two_line_count = 0
    for index, sub in enumerate(timeline.get('subtitles', [])):
        text = sub['text']
        try:
            lines, size, max_width = layout_subtitle_lines(
                text, fonts, args.size, args.min_size, available, args.max_lines, keywords=keywords,
            )
        except ValueError as err:
            raise ValueError(f'Subtitle {index + 1}: {err}') from err

        if len(lines) > 1:
            two_line_count += 1

        start, end = timestamp(sub['start'], True), timestamp(sub['end'], True)
        if start == end or timestamp(sub['start']) == timestamp(sub['end']):
            raise ValueError('Subtitle interval collapses at ASS/SRT time precision.')

        styled_lines = []
        for line in lines:
            styled_line = line
            if kw_pattern:
                # Reset color only (NEVER {\r}) so per-line \fs{size} and \q2 stay intact after keywords
                reset_color = rf'{{\c{args.primary_color}&}}'
                styled_line = kw_pattern.sub(
                    lambda m: rf'{{\c{hl_color}&}}{m.group(0)}{reset_color}',
                    styled_line,
                )
            styled_lines.append(styled_line)

        styled_text = r'\N'.join(styled_lines)
        override = f'{{\\q2\\fs{size}}}'
        body.append(f'Dialogue: 0,{start},{end},Caption,,0,0,0,,{fade_tag}{override}{styled_text}')
        srt.append(f'{index + 1}\n{timestamp(sub["start"])} --> {timestamp(sub["end"])}\n' + '\n'.join(lines))
        metrics.append({
            'id': sub.get('id', str(index + 1)),
            'size': size,
            'lines': len(lines),
            'width': round(max_width, 1),
            'text': text,
            'wrapped': '\n'.join(lines),
        })

    fields = ('Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, '
              'Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, '
              'Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding')
    values = [
        'Caption', args.font_name, str(args.size),
        args.primary_color, hl_color, args.outline_color, args.outline_color,
        '-1', '0', '0', '0', '100', '100', '0.4', '0',
        '1', f'{args.outline:g}', f'{args.shadow:g}', '2',
        str(args.margin), str(args.margin), str(args.bottom), '1',
    ]
    if len(fields.split(',')) != len(values):
        raise ValueError('ASS style field count mismatch.')
    header = (f'[Script Info]\nScriptType: v4.00+\nPlayResX: {timeline["width"]}\n'
              f'PlayResY: {timeline["height"]}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n'
              f'[V4+ Styles]\nFormat: {fields}\nStyle: {",".join(values)}\n\n'
              '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
    output.mkdir(parents=True)
    (output / 'captions.ass').write_text(header + '\n'.join(body) + '\n', encoding='utf-8-sig')
    (output / 'captions.srt').write_text('\n\n'.join(srt) + '\n', encoding='utf-8')
    (output / 'metrics.json').write_text(json.dumps({
        'timeline_sha256': sha256(args.timeline), 'font_sha256': sha256(args.font),
        'ass_sha256': sha256(output / 'captions.ass'),
        'font_name': args.font_name, 'available_width': available, 'max_lines': args.max_lines,
        'two_line_count': two_line_count, 'subtitles': metrics,
        'keywords_count': len(keywords),
        'text_and_audio_alignment': 'must_be_verified_before_this_step',
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    mode_label = f'up to {args.max_lines}-line ({two_line_count} wrapped)' if args.max_lines > 1 else 'single-line'
    print(f'Generated {len(body)} {mode_label} captions (size={args.size}, bottom={args.bottom}, kw={len(keywords)}) in {output}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('timeline', type=Path)
    parser.add_argument('--font', required=True, type=Path)
    parser.add_argument('--font-name', required=True, help='Installed family used by libass, matching --font.')
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--size', type=int, default=88)
    parser.add_argument('--min-size', type=int, default=78)
    parser.add_argument('--margin', type=int, default=40)
    parser.add_argument('--bottom', type=int, default=290)
    parser.add_argument('--outline', type=float, default=5.6)
    parser.add_argument('--shadow', type=float, default=2.4)
    parser.add_argument('--max-lines', type=int, default=2, help='Maximum subtitle lines (1 or 2; default 2).')
    parser.add_argument('--primary-color', default='&H00FFFFFF')
    parser.add_argument('--highlight-color', default='&H004DD3FC')
    parser.add_argument('--outline-color', default='&H0018120E')
    parser.add_argument('--keywords', default='', help='Comma-separated keywords to highlight in amber-gold.')
    parser.add_argument('--keywords-json', type=Path, help='JSON list or storyboard.json with goldKeywords.')
    parser.add_argument('--fade-ms', default='30,20', help='ASS fade in,out milliseconds (empty to disable).')
    parser.add_argument('--overwrite', action='store_true', help='Replace existing --out directory safely.')
    try:
        build(parser.parse_args())
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f'STOP: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
