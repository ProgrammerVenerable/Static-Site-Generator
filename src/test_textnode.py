import unittest

from textnode import TextNode, TextType
from functions import *
from htmlnode import LeafNode


class TestTextNode(unittest.TestCase):

    def test_eq(self):
        node1 = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)

        self.assertEqual(node1, node2)

    def test_not_equal_different_type(self):
        node1 = TextNode("Ligma", TextType.TEXT)
        node2 = TextNode("Ligma", TextType.BOLD)

        self.assertNotEqual(node1, node2)

    def test_eq_link_nodes(self):
        node1 = TextNode(
            "Link to somewhere",
            TextType.LINK,
            url="https://somewhere.com"
        )

        node2 = TextNode(
            "Link to somewhere",
            TextType.LINK,
            url="https://somewhere.com"
        )

        self.assertEqual(node1, node2)

    def test_not_equal_different_text(self):
        node1 = TextNode("Hello", TextType.TEXT)
        node2 = TextNode("World", TextType.TEXT)

        self.assertNotEqual(node1, node2)

    def test_not_equal_different_url(self):
        node1 = TextNode(
            "Google",
            TextType.LINK,
            url="https://google.com"
        )

        node2 = TextNode(
            "Google",
            TextType.LINK,
            url="https://youtube.com"
        )

        self.assertNotEqual(node1, node2)

    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    def test_bold(self):
        node = TextNode("This is bolded", TextType.BOLD)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node, LeafNode("b", "This is bolded"))

    def test_link(self):
        node = TextNode("Click", TextType.LINK, "https://lockin.com")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node, LeafNode("a", "Click", {"href": "https://lockin.com"}))

    def test_img(self):
        node = TextNode("could be you", TextType.IMAGE, 'https://betterme.com')
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node, LeafNode("img", "", {"src": 'https://betterme.com', "alt": "could be you"}))

    def test_splitting_nodes(self):
        node = TextNode("I _tried_", TextType.TEXT)
        result = split_nodes_delimiter([node], "_", TextType.ITALIC)
        expected = [
            TextNode("I ", TextType.TEXT),
            TextNode("tried", TextType.ITALIC)
            ]
        
        self.assertEqual(result, expected)

    def test_split_bold_nodes(self):
        node = TextNode(
            "This is **bold** text",
            TextType.TEXT
        )

        result = split_nodes_delimiter(
            [node],
            "**",
            TextType.BOLD
        )

        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
        ]

        self.assertEqual(result, expected)

    def test_split_code_nodes(self):
        node = TextNode(
            "Use `print()` here",
            TextType.TEXT
        )

        result = split_nodes_delimiter(
            [node],
            "`",
            TextType.CODE
        )

        expected = [
            TextNode("Use ", TextType.TEXT),
            TextNode("print()", TextType.CODE),
            TextNode(" here", TextType.TEXT),
        ]

        self.assertEqual(result, expected)

    def test_split_starts_with_bold(self):
        node = TextNode(
            "**bold** text",
            TextType.TEXT
        )

        result = split_nodes_delimiter(
            [node],
            "**",
            TextType.BOLD
        )

        expected = [
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
        ]

        self.assertEqual(result, expected)

    def test_split_ends_with_bold(self):
        node = TextNode(
            "text **bold**",
            TextType.TEXT
        )

        result = split_nodes_delimiter(
            [node],
            "**",
            TextType.BOLD
        )

        expected = [
            TextNode("text ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
        ]

        self.assertEqual(result, expected)

    def test_invalid_markdown_raises_exception(self):
        node = TextNode(
            "This is **broken markdown",
            TextType.TEXT
        )

        with self.assertRaises(Exception):
            split_nodes_delimiter(
                [node],
                "**",
                TextType.BOLD
            )

    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_markdown_links(self):
        matches = extract_markdown_links("This is text with a link [to google](https://google.com)")

        self.assertListEqual([("to google", "https://google.com")], matches)

    def test_extract_multiple_markdown_images(self):
        matches = extract_markdown_images(
            "![cat](cat.png) and ![dog](dog.png)"
        )

        self.assertListEqual(
            [
                ("cat", "cat.png"),
                ("dog", "dog.png")
            ],
            matches
        )

    def test_extract_multiple_markdown_links(self):
        matches = extract_markdown_links(
            "[Google](https://google.com) and [YouTube](https://youtube.com)"
        )

        self.assertListEqual(
            [
                ("Google", "https://google.com"),
                ("YouTube", "https://youtube.com")
            ],
            matches
        )

    def test_extract_no_images(self):
        matches = extract_markdown_images(
            "This text has no images"
        )

        self.assertListEqual([], matches)

    def test_extract_no_links(self):
        matches = extract_markdown_links(
            "This text has no links"
        )

        self.assertListEqual([], matches)

    def test_extract_images_ignores_links(self):
        matches = extract_markdown_images(
            "![cat](cat.png) and [Google](google.com)"
        )

        self.assertListEqual(
            [("cat", "cat.png")],
            matches
        )

    def test_extract_links_ignores_images(self):
        matches = extract_markdown_links(
            "![cat](cat.png) and [Google](google.com)"
        )

        self.assertListEqual(
            [("Google", "google.com")],
            matches
        )

    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_links(self):
        node = TextNode(
            "Remove [instagram](https://instagram.com) from your life, as well as [twitter](https://x.com)",
            TextType.TEXT
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("Remove ", TextType.TEXT),
                TextNode("instagram", TextType.LINK, "https://instagram.com"),
                TextNode(" from your life, as well as ", TextType.TEXT),
                TextNode("twitter", TextType.LINK, "https://x.com")
            ],
            new_nodes
        )

    def test_split_images_with_links(self):
        node = TextNode(
            "here is a really cool pic, ![fang yuan](https://i.imgur.com/9Mgtr1f.jpeg), I got from [imgur](https://i.imgur.com)",
            TextType.TEXT
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("here is a really cool pic, ", TextType.TEXT),
                TextNode("fang yuan", TextType.IMAGE, "https://i.imgur.com/9Mgtr1f.jpeg"),
                TextNode(", I got from [imgur](https://i.imgur.com)", TextType.TEXT),
            ],
            new_nodes
        )

    def test_split_links_with_images(self):
        node = TextNode(
            "here is a really cool pic, ![fang yuan](https://i.imgur.com/9Mgtr1f.jpeg), I got from [imgur](https://i.imgur.com)",
            TextType.TEXT
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("here is a really cool pic, ![fang yuan](https://i.imgur.com/9Mgtr1f.jpeg), I got from ", TextType.TEXT),
                TextNode("imgur", TextType.LINK, "https://i.imgur.com")
            ],
            new_nodes
        )

    def test_split_image_only(self):
        node = TextNode(
            "![image](https://i.imgur.com/zjjcJKZ.png)",
            TextType.TEXT
        )

        new_nodes = split_nodes_image([node])

        self.assertListEqual(
            [
                TextNode(
                    "image",
                    TextType.IMAGE,
                    "https://i.imgur.com/zjjcJKZ.png"
                ),
            ],
            new_nodes,
        )

    def test_split_images_no_images(self):
        node = TextNode(
            "There are no images here",
            TextType.TEXT
        )

        new_nodes = split_nodes_image([node])

        self.assertListEqual(
            [node],
            new_nodes
        )

    def test_split_links_no_links(self):
        node = TextNode(
            "There are no links here",
            TextType.TEXT
        )

        new_nodes = split_nodes_link([node])

        self.assertListEqual(
            [node],
            new_nodes
        )

    def test_split_image_at_beginning(self):
        node = TextNode(
            "![cat](cat.png) is my cat",
            TextType.TEXT
        )

        new_nodes = split_nodes_image([node])

        self.assertListEqual(
            [
                TextNode("cat", TextType.IMAGE, "cat.png"),
                TextNode(" is my cat", TextType.TEXT),
            ],
            new_nodes
        )

    def test_split_link_at_end(self):
        node = TextNode(
            "Go to [Google](google.com)",
            TextType.TEXT
        )

        new_nodes = split_nodes_link([node])

        self.assertListEqual(
            [
                TextNode("Go to ", TextType.TEXT),
                TextNode("Google", TextType.LINK, "google.com"),
            ],
            new_nodes
        )

    def test_split_broken_image(self):
        node = TextNode(
            "This is broken ![image](missing",
            TextType.TEXT
        )

        new_nodes = split_nodes_image([node])

        self.assertListEqual(
            [node],
            new_nodes
        )

    def test_text_to_textnodes_basic(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"

        new_nodes = text_to_textnodes(text)
        
        self.assertListEqual(
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            new_nodes
        )

    def test_text_to_textnodes_plain_text(self):
        text = "hello world"

        new_nodes = text_to_textnodes(text)

        self.assertListEqual(
            [TextNode("hello world", TextType.TEXT)],
            new_nodes
        )

    def test_text_to_textnodes_bold_only(self):
        text = "This is **bold** text"

        new_nodes = text_to_textnodes(text)

        self.assertListEqual(
            [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
            ],
            new_nodes
        )

    def test_text_to_textnodes_multiple_bold(self):
        text = "**a** and **b**"

        new_nodes = text_to_textnodes(text)

        self.assertListEqual(
            [
            TextNode("a", TextType.BOLD),
            TextNode(" and ", TextType.TEXT),
            TextNode("b", TextType.BOLD),
            ],
            new_nodes
        )

    def test_text_to_textnodes_mixed_order(self):
        text = "**bold** text `code` more"

        new_nodes = text_to_textnodes(text)

        self.assertListEqual(
            [
            TextNode("bold", TextType.BOLD),
            TextNode(" text ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode(" more", TextType.TEXT),
            ],
            new_nodes
        )

    def test_text_to_textnodes_image_and_link(self):
        text = "![img](url1) and [link](url2)"

        new_nodes = text_to_textnodes(text)

        self.assertListEqual(
            [
            TextNode("img", TextType.IMAGE, "url1"),
            TextNode(" and ", TextType.TEXT),
            TextNode("link", TextType.LINK, "url2"),
            ],
            new_nodes
        )

    def test_text_to_textnodes_adjacent(self):
        text = "**a**_b_`c`"

        new_nodes = text_to_textnodes(text)

        self.assertListEqual(
            [
            TextNode("a", TextType.BOLD),
            TextNode("b", TextType.ITALIC),
            TextNode("c", TextType.CODE),
            ],
            new_nodes
        )

if __name__ == "__main__":
    unittest.main()