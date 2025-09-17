#!/usr/bin/env python3
"""
Text/Markdown to EPUB Converter
A simple, focused application to convert text and markdown files to EPUB format.
"""

import os
import sys
import uuid
import argparse
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

import markdown
from ebooklib import epub


class TextToEpubConverter:
    """Main converter class for text and markdown to EPUB conversion."""

    def __init__(self):
        self.supported_extensions = ['.txt', '.md', '.markdown', '.text']

    def detect_file_type(self, file_path: str) -> str:
        """Detect if file is markdown or plain text."""
        ext = Path(file_path).suffix.lower()
        if ext in ['.md', '.markdown']:
            return 'markdown'
        elif ext in ['.txt', '.text']:
            # Try to detect markdown in txt files
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return self._detect_markdown_content(content)
        else:
            return 'text'

    def _detect_markdown_content(self, content: str) -> str:
        """Detect if content contains markdown syntax."""
        markdown_indicators = [
            content.strip().startswith('#'),
            '**' in content or '__' in content,
            '*' in content and not content.count('*') == 1,
            '```' in content,
            '[' in content and '](' in content,
            '|' in content and '-' in content,
            content.strip().startswith('-') or content.strip().startswith('*'),
            '> ' in content,
        ]

        # If 2 or more indicators, likely markdown
        if sum(markdown_indicators) >= 2:
            return 'markdown'
        return 'text'

    def convert_to_html(self, content: str, content_type: str = 'auto') -> str:
        """Convert content to HTML based on type."""
        if content_type == 'auto':
            content_type = self._detect_markdown_content(content)

        if content_type == 'markdown':
            # Enhanced markdown processing
            extensions = [
                'codehilite',
                'fenced_code',
                'tables',
                'toc',
                'nl2br',
                'sane_lists',
                'smarty',
                'attr_list'
            ]

            try:
                html_content = markdown.markdown(
                    content,
                    extensions=extensions,
                    extension_configs={
                        'codehilite': {
                            'css_class': 'highlight',
                            'use_pygments': True
                        },
                        'toc': {'anchorlink': True}
                    }
                )
            except Exception:
                # Fallback to basic markdown if extensions fail
                html_content = markdown.markdown(content)
        else:
            # Plain text processing
            paragraphs = content.split('\n\n')
            html_paragraphs = []

            for para in paragraphs:
                para = para.strip()
                if para:
                    para = para.replace('\n', '<br>')
                    html_paragraphs.append(f"<p>{para}</p>")

            html_content = '\n'.join(html_paragraphs)

        return html_content

    def get_default_css(self) -> str:
        """Get default CSS styling for EPUB."""
        return """
        body {
            font-family: Georgia, 'Times New Roman', Times, serif;
            line-height: 1.7;
            margin: 2em;
            color: #333;
            max-width: 100%;
        }

        h1, h2, h3, h4, h5, h6 {
            color: #2c3e50;
            margin-top: 2em;
            margin-bottom: 0.5em;
            font-weight: bold;
        }

        h1 {
            font-size: 2.2em;
            border-bottom: 3px solid #3498db;
            padding-bottom: 0.3em;
        }
        h2 {
            font-size: 1.8em;
            border-bottom: 2px solid #95a5a6;
            padding-bottom: 0.2em;
        }
        h3 { font-size: 1.4em; color: #34495e; }
        h4 { font-size: 1.2em; color: #34495e; }

        p {
            margin-bottom: 1em;
            text-align: justify;
        }

        code {
            background-color: #f8f9fa;
            padding: 2px 6px;
            border-radius: 4px;
            font-family: 'Courier New', Monaco, monospace;
            font-size: 0.9em;
            color: #e74c3c;
        }

        pre {
            background-color: #2c3e50;
            color: #ecf0f1;
            padding: 1.5em;
            border-radius: 8px;
            overflow-x: auto;
            margin: 1.5em 0;
            font-family: 'Courier New', Monaco, monospace;
            font-size: 0.85em;
            line-height: 1.4;
        }

        pre code {
            background: none;
            padding: 0;
            color: inherit;
            border-radius: 0;
        }

        ul, ol {
            margin: 1em 0;
            padding-left: 2em;
        }

        li {
            margin-bottom: 0.5em;
        }

        table {
            border-collapse: collapse;
            width: 100%;
            margin: 1.5em 0;
            font-size: 0.9em;
        }

        th, td {
            border: 1px solid #bdc3c7;
            padding: 0.8em;
            text-align: left;
        }

        th {
            background-color: #ecf0f1;
            font-weight: bold;
            color: #2c3e50;
        }

        tr:nth-child(even) {
            background-color: #f8f9fa;
        }

        blockquote {
            border-left: 4px solid #3498db;
            margin: 1.5em 0;
            padding: 1em 1.5em;
            background-color: #f8f9fa;
            font-style: italic;
            color: #555;
        }

        a {
            color: #3498db;
            text-decoration: none;
        }

        a:hover {
            text-decoration: underline;
        }

        img {
            max-width: 100%;
            height: auto;
            margin: 1em 0;
            border-radius: 4px;
        }

        hr {
            border: none;
            border-top: 2px solid #bdc3c7;
            margin: 2em 0;
        }

        .highlight {
            background-color: #2c3e50;
            color: #ecf0f1;
            border-radius: 8px;
            padding: 1.5em;
            margin: 1.5em 0;
            overflow-x: auto;
        }
        """

    def create_epub(self,
                   input_file: str,
                   output_file: Optional[str] = None,
                   title: Optional[str] = None,
                   author: str = "Unknown Author",
                   css_file: Optional[str] = None,
                   force_type: Optional[str] = None) -> str:
        """Create EPUB from input file."""

        # Read input file
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Generate title if not provided
        if not title:
            title = Path(input_file).stem.replace('_', ' ').replace('-', ' ').title()

        # Generate output filename if not provided
        if not output_file:
            output_file = Path(input_file).with_suffix('.epub').name

        # Detect content type
        content_type = force_type or self.detect_file_type(input_file)

        # Convert to HTML
        html_content = self.convert_to_html(content, content_type)

        # Create EPUB book
        book = epub.EpubBook()
        book.set_identifier(str(uuid.uuid4()))
        book.set_title(title)
        book.set_language('en')
        book.add_author(author)

        # Create chapter
        chapter = epub.EpubHtml(
            title=title,
            file_name='chapter_1.xhtml',
            lang='en'
        )

        chapter.content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{title}</title>
            <meta charset="utf-8"/>
        </head>
        <body>
            <h1>{title}</h1>
            {html_content}
        </body>
        </html>
        """

        book.add_item(chapter)

        # Add CSS
        if css_file and os.path.exists(css_file):
            with open(css_file, 'r', encoding='utf-8') as f:
                css_content = f.read()
        else:
            css_content = self.get_default_css()

        nav_css = epub.EpubItem(
            uid="nav_css",
            file_name="style/nav.css",
            media_type="text/css",
            content=css_content
        )
        book.add_item(nav_css)
        chapter.add_item(nav_css)

        # Add navigation
        book.toc = [epub.Link("chapter_1.xhtml", title, "chapter_1")]
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())

        # Add spine
        book.spine = ['nav', chapter]

        # Write EPUB file
        epub.write_epub(output_file, book, {})

        return output_file

    def convert_multiple(self,
                        input_files: List[str],
                        output_dir: Optional[str] = None,
                        author: str = "Unknown Author",
                        css_file: Optional[str] = None) -> List[str]:
        """Convert multiple files to EPUB."""
        results = []

        for input_file in input_files:
            try:
                if output_dir:
                    output_file = os.path.join(
                        output_dir,
                        Path(input_file).with_suffix('.epub').name
                    )
                else:
                    output_file = None

                result = self.create_epub(
                    input_file=input_file,
                    output_file=output_file,
                    author=author,
                    css_file=css_file
                )
                results.append(result)
                print(f"Converted: {input_file} -> {result}")

            except Exception as e:
                print(f"Error converting {input_file}: {e}")
                results.append(None)

        return results


def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(
        description="Convert text and markdown files to EPUB format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s document.md
  %(prog)s -t "My Book" -a "Author Name" document.txt
  %(prog)s -o output.epub --force-markdown text_file.txt
  %(prog)s --batch *.md
  %(prog)s --css custom.css document.md
        """
    )

    # Input options
    parser.add_argument('input', nargs='*', help='Input file(s) to convert')
    parser.add_argument('--batch', action='store_true',
                       help='Process multiple files (use with wildcards)')

    # Output options
    parser.add_argument('-o', '--output', help='Output EPUB file path')
    parser.add_argument('--output-dir', help='Output directory for batch processing')

    # Content options
    parser.add_argument('-t', '--title', help='Book title (auto-generated if not provided)')
    parser.add_argument('-a', '--author', default='Unknown Author', help='Book author')
    parser.add_argument('--css', help='Custom CSS file for styling')

    # Processing options
    parser.add_argument('--force-markdown', action='store_true',
                       help='Force treat input as markdown')
    parser.add_argument('--force-text', action='store_true',
                       help='Force treat input as plain text')

    # Info options
    parser.add_argument('--list-supported', action='store_true',
                       help='List supported file extensions')
    parser.add_argument('--version', action='version', version='%(prog)s 1.0.0')

    args = parser.parse_args()

    # Initialize converter
    converter = TextToEpubConverter()

    # List supported extensions
    if args.list_supported:
        print("Supported file extensions:")
        for ext in converter.supported_extensions:
            print(f"  {ext}")
        return

    # Check input
    if not args.input:
        parser.error("No input files specified")

    # Handle force options
    force_type = None
    if args.force_markdown and args.force_text:
        parser.error("Cannot use both --force-markdown and --force-text")
    elif args.force_markdown:
        force_type = 'markdown'
    elif args.force_text:
        force_type = 'text'

    try:
        if args.batch or len(args.input) > 1:
            # Batch processing
            if args.output:
                parser.error("Cannot specify --output with batch processing. Use --output-dir instead.")

            results = converter.convert_multiple(
                input_files=args.input,
                output_dir=args.output_dir,
                author=args.author,
                css_file=args.css
            )

            successful = sum(1 for r in results if r is not None)
            print(f"\nBatch conversion complete: {successful}/{len(results)} files converted successfully")

        else:
            # Single file processing
            input_file = args.input[0]

            if not os.path.exists(input_file):
                print(f"Error: Input file '{input_file}' not found")
                sys.exit(1)

            result = converter.create_epub(
                input_file=input_file,
                output_file=args.output,
                title=args.title,
                author=args.author,
                css_file=args.css,
                force_type=force_type
            )

            print(f"Successfully converted: {input_file} -> {result}")

            # Show file info
            file_size = os.path.getsize(result)
            print(f"  Output size: {file_size:,} bytes")
            print(f"  Content type: {converter.detect_file_type(input_file)}")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()