"""Explicit official-policy refresh, offline status, and deliberate review acknowledgement."""
import argparse
from datetime import datetime, timezone
import difflib
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen

SOURCES = {
    'submission': 'https://support.curseforge.com/support/solutions/articles/9000197241-creating-and-submitting-a-project',
    'page_guidance': 'https://support.curseforge.com/support/solutions/articles/9000199552-project-submission-guide-and-tips',
    'moderation': 'https://support.curseforge.com/support/solutions/articles/9000197279-moderation-policies',
    'wow_flavors': 'https://support.curseforge.com/support/solutions/articles/9000209856-multi-toc-for-world-of-warcraft-addons',
    'blizzard_policy': 'https://eu.forums.blizzard.com/en/wow/t/wow-user-interface-add-on-development-policy/1642',
}

class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.skip = 0
        self.parts = []
        self.found = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get('class', '').split()
        if self.depth:
            if tag not in ('br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'wbr'):
                self.depth += 1
            if tag in ('script', 'style'):
                self.skip += 1
            if tag == 'a' and not self.skip and attrs.get('href'):
                self.parts.append('[link: ' + attrs['href'] + ']')
        elif not self.found and (any('article-body' in c or 'article_body' in c for c in classes) or 'cooked' in classes or attrs.get('id') == 'article-body' or (tag == 'div' and 'post' in classes and attrs.get('itemprop') == 'text')):
            self.depth = 1
            self.found = True

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in ('br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'wbr'):
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.depth:
            if tag in ('script', 'style') and self.skip:
                self.skip -= 1
            self.depth -= 1

    def handle_data(self, data):
        if self.depth and not self.skip:
            value = re.sub(r'\s+', ' ', data).strip()
            if value:
                self.parts.append(value)


def normalize(html):
    parser = ArticleParser()
    parser.feed(html)
    text = '\n'.join(parser.parts)
    if not parser.found or len(text) < 400:
        raise ValueError('Official article body missing or suspiciously short; review the page/parser.')
    return text


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def fingerprint(pages):
    return digest(json.dumps({k: {'url': v['url'], 'sha256': digest(v['text'])} for k, v in pages.items()}, sort_keys=True))


def read(path):
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else None


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.new')
    temporary.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8', newline='\n')
    temporary.replace(path)


def paths(root):
    root = root.resolve(strict=True)
    targets = [root / 'internal_dev/release_policy_review.json', root / 'internal_dev/tests_tools/.release-policy-cache/latest.json', root / 'internal_dev/tests_tools/.release-policy-cache/reviewed.json']
    for target in targets:
        for part in [target, *target.parents]:
            if part == root:
                break
            if part.is_symlink() or (hasattr(part, 'is_junction') and part.is_junction()):
                raise ValueError('Refusing linked policy metadata/cache paths.')
    return targets


def run(args, fetch=None):
    receipt_path, latest_path, reviewed_path = paths(Path(args.root))
    receipt, latest, reviewed = read(receipt_path), read(latest_path), read(reviewed_path)
    now = datetime.now(timezone.utc).isoformat()
    if args.refresh:
        pages, errors = {}, {}
        for key, url in SOURCES.items():
            try:
                if fetch:
                    html = fetch(url)
                else:
                    with urlopen(Request(url, headers={'User-Agent': 'WoW-release-policy-review/1.0'}), timeout=30) as response:
                        if response.status != 200:
                            raise ValueError('Unexpected HTTP status')
                        html = response.read(4_000_001)
                        if len(html) > 4_000_000:
                            raise ValueError('Article exceeded size limit')
                        html = html.decode('utf-8')
                pages[key] = {'url': url, 'text': normalize(html)}
            except Exception as error:
                errors[key] = str(error)
        latest = {'checkedAt': now, 'pages': pages, 'errors': errors}
        write(latest_path, latest)
        for key, page in pages.items():
            before = (reviewed or {}).get('pages', {}).get(key, {}).get('text', '')
            if not before:
                print(key + ': initial article captured; inspect latest.json before acknowledgement.')
            elif before != page['text']:
                print('\n'.join(difflib.unified_diff(before.splitlines(), page['text'].splitlines(), fromfile=key + ':reviewed', tofile=key + ':latest')))
    if args.accept_review:
        if not latest or latest['errors'] or set(latest['pages']) != set(SOURCES):
            raise ValueError('A complete successful refresh is required before acknowledgement.')
        token = fingerprint(latest['pages'])
        if token != args.accept_review or any(latest['pages'][k]['url'] != v for k, v in SOURCES.items()):
            raise ValueError('Review fingerprint/source set mismatch; inspect the latest refresh first.')
        write(reviewed_path, latest)
        receipt = {'reviewedAt': now, 'fingerprint': token, 'sources': {k: {'url': v['url'], 'sha256': digest(v['text'])} for k, v in latest['pages'].items()}}
        write(receipt_path, receipt)
    if not latest:
        print('Release policies: NEVER CHECKED. Run --refresh before release work.')
        return 1
    if latest['errors'] or set(latest['pages']) != set(SOURCES):
        print('Release policies: CHECK FAILED / INCOMPLETE: ' + json.dumps(latest['errors']))
        return 1
    if any(latest['pages'][k]['url'] != v for k, v in SOURCES.items()):
        print('Release policies: SOURCE SET CHANGED; refresh required.')
        return 1
    token = fingerprint(latest['pages'])
    changed = not receipt or receipt.get('fingerprint') != token
    print(f"Release policies: {'REVIEW REQUIRED' if changed else 'MATCH REVIEWED BASELINE'}; last checked {latest['checkedAt']}.")
    print('Review fingerprint: ' + token)
    print('Matching saved text means no detected change, not proof of compliance. Check sources during the initial requirements review; repeat only if that review may be out of date.')
    return 1 if changed else 0


def main():
    sys.stdout.reconfigure(errors='backslashreplace')
    sys.stderr.reconfigure(errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, help='Development repository root')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--refresh', action='store_true', help='Fetch official article bodies and show changes; never acknowledge')
    mode.add_argument('--accept-review', metavar='SHA256', help='Acknowledge the inspected latest fingerprint after updating guidance')
    args = parser.parse_args()
    try:
        return run(args)
    except Exception as error:
        print('Release policies: ERROR: ' + str(error), file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
