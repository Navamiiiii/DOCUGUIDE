"""Regression checks for the Service Finder. Run: python3 -m unittest tests.test_service_finder"""
import unittest

from service_finder import details_markdown, find_services, get_services, match_text


class ServiceFinderTests(unittest.TestCase):
    def test_text_matches_known_purposes(self):
        self.assertEqual(match_text("I need a scholarship"), ["scholarship"])
        self.assertEqual(match_text("I am applying for a government job"), ["government job"])
        self.assertEqual(match_text("I need a bank loan"), ["bank loan"])

    def test_text_can_match_multiple_purposes(self):
        matches = match_text("I need a scholarship for college admission")
        self.assertEqual(matches, ["scholarship", "admission"])

    def test_unknown_text_does_not_guess(self):
        services, message = find_services(None, "I need a ration card")
        self.assertEqual(services, [])
        self.assertIn("couldn't match", message)

    def test_free_text_returns_relevant_catalogue_services(self):
        services, message = find_services(None, "I need a bank loan")
        self.assertEqual(message, "")
        self.assertEqual(
            [service["service_name"] for service in services],
            ["Income Certificate", "Residence Certificate"],
        )

    def test_free_text_takes_precedence_over_selected_purpose(self):
        services, message = find_services("Scholarship", "I need a bank loan")
        self.assertEqual(message, "")
        self.assertEqual(
            [service["service_name"] for service in services],
            ["Income Certificate", "Residence Certificate"],
        )

    def test_other_returns_all_supported_services(self):
        self.assertEqual(len(get_services(["other"])), 4)

    def test_na_is_not_presented_as_a_required_document(self):
        details = details_markdown("Birth Certificate")
        self.assertIn("- No documents listed", details)
        self.assertNotIn("- NA", details)


if __name__ == "__main__":
    unittest.main()
