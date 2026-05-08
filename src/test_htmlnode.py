import unittest

from htmlnode import HTMLNode


class TestHtmlNode(unittest.TestCase):

    def test_eq(self):
        node1 = HTMLNode("p", "This is not a paragraph")
        node2 = HTMLNode("p", "This is not a paragraph")

        self.assertEqual(node1, node2)

    def test_not_equal_different_value(self):
        node1 = HTMLNode("h1", "HEAD", [HTMLNode("p", "hi")])

        node2 = HTMLNode("h1", "HEADING", [HTMLNode("p", "hi")])

        self.assertNotEqual(node1, node2)

    def test_not_equal_different_children(self):
        node1 = HTMLNode("h1", "HEADING", [HTMLNode("p", "hi")])

        node2 = HTMLNode("h1", "HEADING", [HTMLNode("p", "high")])

        self.assertNotEqual(node1, node2)

    def test_not_equal_different_tag(self):
        node1 = HTMLNode("p", "hello")
        node2 = HTMLNode("h1", "hello")

        self.assertNotEqual(node1, node2)

    def test_props_to_html_single_prop(self):
        node = HTMLNode(
            "a",
            "Google",
            None,
            {"href": "https://google.com"}
        )

        self.assertEqual(
            node.props_to_html(),
            ' href="https://google.com"'
        )

    def test_props_to_html_multiple_props(self):
        node = HTMLNode(
            "a",
            "Google",
            None,
            {
                "href": "https://google.com",
                "target": "_blank"
            }
        )

        self.assertEqual(
            node.props_to_html(),
            ' href="https://google.com" target="_blank"'
        )

    def test_props_to_html_no_props(self):
        node = HTMLNode("p", "Hello")

        self.assertEqual(node.props_to_html(), "")



if __name__ == "__main__":
    unittest.main()