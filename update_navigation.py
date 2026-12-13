#!/usr/bin/env python3

"""
Migrate website pages to the shared navigation component.

Run from the root of the website repository:

    python3 update_navigation.py
"""

from pathlib import Path
import os
import re
import shutil


ROOT = Path(__file__).resolve().parent

BACKUP = ROOT.parent / (
    ROOT.name + "-navigation-backup"
)

# Find the existing navigation list.

NAV_PATTERN = re.compile(
    r'<ul\b[^>]*\bclass\s*=\s*'
    r'(["\'])[^"\']*\bnav-links\b'
    r'[^"\']*\1[^>]*>.*?</ul\s*>',
    re.IGNORECASE | re.DOTALL
)

# Match the end of the HTML head.

HEAD_END = re.compile(
    r'</head\s*>',
    re.IGNORECASE
)

# Match the end of the HTML body.

BODY_END = re.compile(
    r'</body\s*>',
    re.IGNORECASE
)


def relative_url(target, html_file):

    return Path(
        os.path.relpath(
            ROOT / target,
            html_file.parent
        )
    ).as_posix()


def update_file(html_file):

    relative_file = html_file.relative_to(ROOT)

    original = html_file.read_text(
        encoding="utf-8"
    )

    content = original

    # Replace the old navigation list.

    if 'id="shared-navigation"' not in content:

        matches = list(
            NAV_PATTERN.finditer(content)
        )

        if len(matches) != 1:

            print(
                f"SKIPPED: {relative_file} "
                f"({len(matches)} navigation lists found)"
            )

            return False

        content = NAV_PATTERN.sub(
            '<div id="shared-navigation"></div>',
            content,
            count=1
        )

    # Determine correct relative paths.

    css_path = relative_url(
        "assets/navigation.css",
        html_file
    )

    js_path = relative_url(
        "assets/navigation.js",
        html_file
    )

    # Add the stylesheet.

    if "navigation.css" not in content:

        if not HEAD_END.search(content):

            print(
                f"SKIPPED: {relative_file} "
                "(no closing head tag)"
            )

            return False

        css_tag = (
            f'    <link rel="stylesheet" '
            f'href="{css_path}">\n'
        )

        content = HEAD_END.sub(
            lambda match: css_tag + match.group(0),
            content,
            count=1
        )

    # Add the JavaScript.

    if "navigation.js" not in content:

        if not BODY_END.search(content):

            print(
                f"SKIPPED: {relative_file} "
                "(no closing body tag)"
            )

            return False

        js_tag = (
            f'    <script src="{js_path}">'
            f'</script>\n'
        )

        content = BODY_END.sub(
            lambda match: js_tag + match.group(0),
            content,
            count=1
        )

    if content == original:

        print(
            f"UNCHANGED: {relative_file}"
        )

        return False

    # Back up the original HTML outside the repository.

    backup_file = BACKUP / relative_file

    backup_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not backup_file.exists():

        shutil.copy2(
            html_file,
            backup_file
        )

    # Save updated HTML.

    html_file.write_text(
        content,
        encoding="utf-8"
    )

    print(
        f"UPDATED: {relative_file}"
    )

    return True


def main():

    required_files = [

        ROOT / "assets/navigation.css",
        ROOT / "assets/navigation.js"

    ]

    for required_file in required_files:

        if not required_file.exists():

            raise SystemExit(
                f"Missing required file: {required_file}"
            )

    html_files = sorted(
        ROOT.rglob("*.html")
    )

    updated = 0

    print("\nUpdating website navigation...\n")

    for html_file in html_files:

        relative_file = html_file.relative_to(ROOT)

        # Ignore hidden directories.

        if any(
            part.startswith(".")
            for part in relative_file.parts
        ):
            continue

        # Preserve the archived homepage.

        if html_file.name == "oldindex.html":
            continue

        if update_file(html_file):
            updated += 1

    print("\nMigration complete.")

    print(
        f"Updated pages: {updated}"
    )

    print(
        f"Original HTML backup: {BACKUP}"
    )


if __name__ == "__main__":
    main()