import unittest

from textnode import TextNode, TextType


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


if __name__ == "__main__":
    unittest.main()