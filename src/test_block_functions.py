import unittest

from functions import markdown_to_blocks, block_to_block_type, markdown_to_html_node, extract_title
from blocktypes import BlockType

class TestBlockFunc(unittest.TestCase):

        def test_markdown_to_blocks(self):
            md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
    """
            blocks = markdown_to_blocks(md)
            self.assertEqual(
                blocks,
                [
                    "This is **bolded** paragraph",
                    "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                    "- This is a list\n- with items",
                ],
            )

        def test_markdown_to_blocks_newlines(self):
            md = """
This is **bolded** paragraph




This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
            blocks = markdown_to_blocks(md)
            self.assertEqual(
                blocks,
                [
                    "This is **bolded** paragraph",
                    "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                    "- This is a list\n- with items",
                ],
            )

        def test_block_to_block_type_with_code(self):
            block = """```
print('Hello World')```"""

            block_type = block_to_block_type(block)

            self.assertEqual(block_type, BlockType.CODE)

        def test_block_to_block_type_with_heading(self):
            block = """## A Heading"""
            block_type = block_to_block_type(block)

            self.assertEqual(block_type, BlockType.HEADING)

        def test_block_to_block_type_with_quotes(self):
            block = """> To goon, or  not to goon
> To confuse your enemy, you must confuse yourself
>go go ga ga"""

            block_type = block_to_block_type(block)

            self.assertEqual(block_type, BlockType.QUOTE)

        def test_block_to_block_type_with_u_list(self):
            block = """- orange
- banana"""
            block_type = block_to_block_type(block)
            self.assertEqual(block_type, BlockType.UNORDERED_LIST)

        def test_block_to_block_type_with_o_list(self):
            block = """1. python
2. Javascript
3. Java"""
            block_type = block_to_block_type(block)

            self.assertEqual(block_type, BlockType.ORDERED_LIST)

        def test_block_to_block_type_with_edge_cases(self):
            block = "####### Header"

            block_type = block_to_block_type(block)

            self.assertNotEqual(block_type, BlockType.HEADING)

        def test_block_to_block_type_with_edge_cases_2(self):
            block = """1. python
2. Javascript
3.Java"""
            block_type = block_to_block_type(block)
            self.assertNotEqual(block_type, BlockType.ORDERED_LIST)

        def test_paragraphs(self):
            md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

        """

            node = markdown_to_html_node(md)
            html = node.to_html()
            self.assertEqual(
                html,
                "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
            )
        
        def test_codeblock(self):
            md = """
        ```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

            node = markdown_to_html_node(md)
            html = node.to_html()
            self.assertEqual(
                html,
                "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
            )
        def test_heading(self):
            md = """
# This is a **heading**
"""

            node = markdown_to_html_node(md)
            html = node.to_html()

            self.assertEqual(
                html,
                "<div><h1>This is a <b>heading</b></h1></div>"
            )

        def test_multiple_headings(self):
            md = """
# Heading 1

## Heading 2

### Heading 3
"""

            node = markdown_to_html_node(md)
            html = node.to_html()

            self.assertEqual(
                html,
                "<div><h1>Heading 1</h1><h2>Heading 2</h2><h3>Heading 3</h3></div>"
            )

        def test_unordered_list(self):
            md = """
- item one
- item two
- item three
"""

            node = markdown_to_html_node(md)
            html = node.to_html()

            self.assertEqual(
                html,
                "<div><ul><li>item one</li><li>item two</li><li>item three</li></ul></div>"
            )

        def test_ordered_list(self):
            md = """
1. first
2. second
3. third
"""

            node = markdown_to_html_node(md)
            html = node.to_html()

            self.assertEqual(
                html,
                "<div><ol><li>first</li><li>second</li><li>third</li></ol></div>"
            )

        def test_blockquote(self):
            md = """
> this is a quote
> across lines
"""

            node = markdown_to_html_node(md)
            html = node.to_html()

            self.assertEqual(
                html,
                "<div><blockquote>this is a quote across lines</blockquote></div>"
            )

        def test_blockquote_inline(self):
            md = """
> this is **bold**
"""

            node = markdown_to_html_node(md)
            html = node.to_html()

            self.assertEqual(
                html,
                "<div><blockquote>this is <b>bold</b></blockquote></div>"
            )

        def test_list_inline_markdown(self):
            md = """
- **bold**
- _italic_
- `code`
"""

            node = markdown_to_html_node(md)
            html = node.to_html()

            self.assertEqual(
                html,
                "<div><ul><li><b>bold</b></li><li><i>italic</i></li><li><code>code</code></li></ul></div>"
            )

        def test_links_and_images(self):
            md = """
This is a [link](https://example.com) and ![img](https://example.com/img.png)
"""

            node = markdown_to_html_node(md)
            html = node.to_html()

            self.assertIn(
                '<a href="https://example.com">link</a>',
                html
            )

            self.assertIn(
                '<img src="https://example.com/img.png" alt="img">',
                html
            )

        def test_code_block(self):
            md = """```
**not bold**
_ not italic _
```
"""

            node = markdown_to_html_node(md)
            html = node.to_html()

            self.assertIn("<pre><code>", html)
            self.assertIn("**not bold**", html)
            self.assertIn("_ not italic _", html)

        def test_full_document(self):
            md = """
# Title

This is a **paragraph**

- item 1
- item 2

> quote text

```
code block
```

"""

            node = markdown_to_html_node(md)
            html = node.to_html()

            self.assertIn("<h1>Title</h1>", html)
            self.assertIn("<b>paragraph</b>", html)
            self.assertIn("<ul>", html)
            self.assertIn("<blockquote>quote text</blockquote>", html)
            self.assertIn("<pre><code>", html)

        def test_extract_title_basic(self):
            markdown = "# Hello"

            title = extract_title(markdown)

            self.assertEqual(title, "Hello")

        def test_extract_title_whitespace(self):
            markdown = "   # Hello World   "

            title = extract_title(markdown)

            self.assertEqual(title, "Hello World")

        def test_extract_title_multiline(self):
            markdown = """
        Some paragraph text

        # Main Title

        More text here
        """

            title = extract_title(markdown)

            self.assertEqual(title, "Main Title")

        def test_extract_title_ignore_h2(self):
            markdown = """
        ## Not the title
        """

            with self.assertRaises(ValueError):
                extract_title(markdown)

        def test_extract_title_no_heading(self):
            markdown = """
        This is a paragraph

        Another paragraph
        """

            with self.assertRaises(ValueError):
                extract_title(markdown)

        def test_extract_title_multiple_h1(self):
            markdown = """
        # First Title

        Some text

        # Second Title
        """

            title = extract_title(markdown)

            self.assertEqual(title, "First Title")

        def test_extract_title_empty_h1(self):
            markdown = "# "

            with self.assertRaises(ValueError):
                extract_title(markdown)

        def test_extract_title_invalid_h1(self):
            markdown = "#Hello"

            with self.assertRaises(Exception):
                extract_title(markdown)