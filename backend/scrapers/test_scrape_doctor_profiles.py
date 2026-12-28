import unittest
from unittest.mock import Mock

from scrapper.scrape_doctor_profiles import (
    enrich_rows,
    needs_profile,
    profile_details_from_html,
)


class ScrapeDoctorProfilesTests(unittest.TestCase):
    def test_needs_profile_for_plus_n_rows(self):
        self.assertTrue(needs_profile({"Hidden Location Count (+N)": "2"}))
        self.assertTrue(
            needs_profile(
                {
                    "Hidden Location Count (+N)": "0",
                    "Profile Check Reason": "hidden_locations",
                }
            )
        )
        self.assertFalse(needs_profile({"Hidden Location Count (+N)": "0"}))

    def test_profile_details_collects_main_content_and_skips_scripts(self):
        details = profile_details_from_html(
            "<html><body><header>Ignore header</header><main>"
            "<h1>Dr. Example</h1><p>Consultant</p>"
            "<script>ignore script</script><section><h2>About</h2>"
            "<p>Profile biography.</p></section></main></body></html>"
        )

        self.assertIn("Dr. Example", details)
        self.assertIn("Profile biography.", details)
        self.assertNotIn("Ignore header", details)
        self.assertNotIn("ignore script", details)

    def test_enrich_rows_records_profile_details(self):
        response = Mock(status_code=200, text="<main><h1>Dr. Example</h1></main>")
        session = Mock()
        session.get.return_value = response
        rows = [
            {
                "Doctor Name": "Dr. Example",
                "Hidden Location Count (+N)": "1",
                "Profile Check Reason": "hidden_locations",
                "Profile URL": "https://example.test/doctor",
                "Profile Scrape Status": "pending",
                "Profile Error": "",
            }
        ]

        enriched = enrich_rows(rows, session, delay=0)

        self.assertEqual(enriched[0]["Profile Scrape Status"], "success")
        self.assertIn("Dr. Example", enriched[0]["Profile Details"])
        session.get.assert_called_once_with(
            "https://example.test/doctor",
            timeout=30,
        )


if __name__ == "__main__":
    unittest.main()
