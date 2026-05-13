import unittest

from textnode import TextNode, TextType
from functions import text_node_to_html_node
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


if __name__ == "__main__":
    unittest.main()