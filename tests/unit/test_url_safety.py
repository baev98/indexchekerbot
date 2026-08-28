import unittest

from app.utils.url_safety import InvalidTargetUrl, assert_public_ip_addresses, normalize_target_url


class NormalizeTargetUrlTests(unittest.TestCase):
    def test_adds_https_scheme_and_normalizes_hostname(self):
        target = normalize_target_url("Example.COM/catalog")

        self.assertEqual(target.url, "https://example.com/catalog")
        self.assertEqual(target.origin, "https://example.com")
        self.assertEqual(target.domain, "example.com")

    def test_preserves_explicit_https_port(self):
        target = normalize_target_url("https://example.com:8443/")

        self.assertEqual(target.url, "https://example.com:8443/")
        self.assertEqual(target.origin, "https://example.com:8443")

    def test_rejects_non_http_schemes(self):
        with self.assertRaises(InvalidTargetUrl):
            normalize_target_url("file:///etc/passwd")

    def test_rejects_credentials_in_url(self):
        with self.assertRaises(InvalidTargetUrl):
            normalize_target_url("https://user:password@example.com/")

    def test_rejects_ip_literal_targets(self):
        with self.assertRaises(InvalidTargetUrl):
            normalize_target_url("http://127.0.0.1/admin")

    def test_rejects_malformed_hostname(self):
        with self.assertRaises(InvalidTargetUrl):
            normalize_target_url("https://example .com")


class PublicIpAddressTests(unittest.TestCase):
    def test_allows_public_addresses(self):
        assert_public_ip_addresses(["8.8.8.8", "2606:4700:4700::1111"])

    def test_rejects_loopback_private_and_link_local_addresses(self):
        for address in ("127.0.0.1", "10.0.0.5", "169.254.169.254", "::1", "fc00::1"):
            with self.subTest(address=address):
                with self.assertRaises(InvalidTargetUrl):
                    assert_public_ip_addresses([address])

    def test_rejects_mixed_public_and_private_resolution(self):
        with self.assertRaises(InvalidTargetUrl):
            assert_public_ip_addresses(["8.8.8.8", "192.168.1.1"])

    def test_rejects_an_empty_resolution(self):
        with self.assertRaises(InvalidTargetUrl):
            assert_public_ip_addresses([])


if __name__ == "__main__":
    unittest.main()
