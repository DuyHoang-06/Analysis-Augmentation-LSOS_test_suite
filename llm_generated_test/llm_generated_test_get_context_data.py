import unittest
from unittest.mock import patch, Mock

from django.contrib.auth.views import LoginView


class TestGetContextData(unittest.TestCase):
    """
    Test suite để bao phủ hàm get_context_data().
    """

    def setUp(self):
        self.view = LoginView()
        self.view.redirect_field_name = "next"

    @patch("django.contrib.auth.views.get_current_site")
    @patch("django.views.generic.edit.FormMixin.get_context_data")
    def test_get_context_data_happy_path(
        self,
        mock_super_context,
        mock_get_site
    ):
        """
        Happy Path:
        - context ban đầu từ super
        - request hợp lệ
        - có extra_context
        - trả về đầy đủ site, site_name, redirect URL
        """
        mock_super_context.return_value = {
            "base": "value"
        }

        mock_request = Mock()
        self.view.request = mock_request

        mock_site = Mock()
        mock_site.name = "TestSite"
        mock_get_site.return_value = mock_site

        self.view.get_redirect_url = Mock(
            return_value="/home/"
        )

        self.view.extra_context = {
            "extra_key": "extra_value"
        }

        result = self.view.get_context_data()

        self.assertEqual(result["base"], "value")
        self.assertEqual(result["next"], "/home/")
        self.assertIs(result["site"], mock_site)
        self.assertEqual(result["site_name"], "TestSite")
        self.assertEqual(
            result["extra_key"],
            "extra_value"
        )

        mock_get_site.assert_called_once_with(mock_request)

    @patch("django.contrib.auth.views.get_current_site")
    @patch("django.views.generic.edit.FormMixin.get_context_data")
    def test_get_context_data_extra_context_none(
        self,
        mock_super_context,
        mock_get_site
    ):
        """
        Edge Case:
        extra_context = None.
        """
        mock_super_context.return_value = {}

        mock_request = Mock()
        self.view.request = mock_request

        mock_site = Mock()
        mock_site.name = "TestSite"
        mock_get_site.return_value = mock_site

        self.view.get_redirect_url = Mock(
            return_value="/home/"
        )

        self.view.extra_context = None

        result = self.view.get_context_data()

        self.assertEqual(result["next"], "/home/")
        self.assertIs(result["site"], mock_site)
        self.assertEqual(
            result["site_name"],
            "TestSite"
        )

    @patch("django.contrib.auth.views.get_current_site")
    @patch("django.views.generic.edit.FormMixin.get_context_data")
    def test_get_context_data_missing_request(
        self,
        mock_super_context,
        mock_get_site
    ):
        """
        Edge Case:
        request = None.

        Vì super().get_context_data() đã được mock,
        test tập trung vào việc LoginView xử lý self.request
        khi gọi get_current_site().
        """
        mock_super_context.return_value = {}

        self.view.request = None

        mock_site = Mock()
        mock_site.name = "NoRequestSite"
        mock_get_site.return_value = mock_site

        self.view.get_redirect_url = Mock(
            return_value=""
        )

        self.view.extra_context = None

        result = self.view.get_context_data()

        self.assertEqual(
            result["site_name"],
            "NoRequestSite"
        )
        self.assertEqual(
            result["next"],
            ""
        )

        mock_get_site.assert_called_once_with(None)


if __name__ == "__main__":
    unittest.main()