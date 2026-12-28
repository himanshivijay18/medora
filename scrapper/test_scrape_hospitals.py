import unittest

from scrapper.scrape_hospitals import (
    bangalore_profile_urls,
    parse_hospital_profile,
)


class ScrapeHospitalsTests(unittest.TestCase):
    def test_sitemap_filters_to_unique_bangalore_profiles(self):
        sitemap = (
            "<urlset>"
            "<url><loc>https://www.narayanahealth.org/hospitals-clinics/bangalore/a</loc></url>"
            "<url><loc>https://www.narayanahealth.org/hospitals-clinics/bangalore/a</loc></url>"
            "<url><loc>https://www.narayanahealth.org/hospitals-clinics/delhi/b</loc></url>"
            "</urlset>"
        )

        self.assertEqual(
            bangalore_profile_urls(sitemap),
            ["https://www.narayanahealth.org/hospitals-clinics/bangalore/a"],
        )

    def test_profile_parser_keeps_structured_and_visible_details(self):
        profile_url = "https://www.narayanahealth.org/hospitals-clinics/bangalore/example"
        html = (
            '<script type="application/ld+json">'
            '{"@type":"Hospital","name":"Example Hospital","url":"'
            + profile_url
            + '","description":"Example description","telephone":"tel:12345",'
            '"address":{"@type":"PostalAddress","streetAddress":"Main Road",'
            '"addressLocality":"Bangalore","addressRegion":"Karnataka"}}'
            "</script><main><h1>Example Hospital</h1><p>Profile overview.</p>"
            '<a href="mailto:info@example.org">Email us</a>'
            '<a href="https://maps.example.org">Get directions</a>'
            '<script>ignore script text</script></main>'
        )

        row = parse_hospital_profile(profile_url, html)

        self.assertEqual(
            list(row),
            ["Hospital Name", "Address", "Email", "Contact"],
        )
        self.assertEqual(row["Hospital Name"], "Example Hospital")
        self.assertEqual(row["Address"], "Main Road, Bangalore, Karnataka")
        self.assertEqual(row["Contact"], "12345")
        self.assertEqual(row["Email"], "info@example.org")


if __name__ == "__main__":
    unittest.main()
