import unittest
from unittest.mock import patch, Mock

from django.core.exceptions import ValidationError
from django.contrib.auth.views import PasswordResetConfirmView


class TestGetUser(unittest.TestCase):
    """
    Test suite để bao phủ hàm get_user().
    """

    def setUp(self):
        self.view = PasswordResetConfirmView()

    @patch("django.contrib.auth.views.urlsafe_base64_decode")
    @patch("django.contrib.auth.views.UserModel._meta.pk.to_python")
    @patch("django.contrib.auth.views.UserModel._default_manager.get")
    def test_get_user_happy_path(
        self,
        mock_get,
        mock_to_python,
        mock_decode
    ):
        """
        Happy Path:
        - uidb64 hợp lệ
        - decode thành công
        - PK được chuyển đổi thành công
        - lấy được user từ database
        """
        mock_decode.return_value = b"123"
        mock_to_python.return_value = 123

        mock_user = Mock()
        mock_get.return_value = mock_user

        result = self.view.get_user("valid_uid")

        self.assertIs(result, mock_user)

        mock_decode.assert_called_once_with(
            "valid_uid"
        )

        mock_to_python.assert_called_once_with(
            "123"
        )

        mock_get.assert_called_once_with(
            pk=123
        )

    @patch("django.contrib.auth.views.urlsafe_base64_decode")
    @patch("django.contrib.auth.views.UserModel._meta.pk.to_python")
    def test_get_user_invalid_uid_decode_error(
        self,
        mock_to_python,
        mock_decode
    ):
        """
        Edge Case:
        Decode uidb64 thất bại.

        Hàm get_user() phải xử lý exception
        và trả về None.
        """
        mock_decode.side_effect = ValueError(
            "Invalid base64"
        )

        result = self.view.get_user(
            "invalid_uid"
        )

        self.assertIsNone(result)

        mock_to_python.assert_not_called()

    @patch("django.contrib.auth.views.urlsafe_base64_decode")
    @patch("django.contrib.auth.views.UserModel._meta.pk.to_python")
    @patch("django.contrib.auth.views.UserModel._default_manager.get")
    def test_get_user_user_not_found(
        self,
        mock_get,
        mock_to_python,
        mock_decode
    ):
        """
        Edge Case:
        Decode thành công nhưng user không tồn tại.
        """
        mock_decode.return_value = b"999"
        mock_to_python.return_value = 999

        from django.contrib.auth.models import User

        mock_get.side_effect = User.DoesNotExist

        result = self.view.get_user(
            "valid_but_not_exist"
        )

        self.assertIsNone(result)

        mock_decode.assert_called_once_with(
            "valid_but_not_exist"
        )

        mock_to_python.assert_called_once_with(
            "999"
        )

        mock_get.assert_called_once_with(
            pk=999
        )

    @patch("django.contrib.auth.views.urlsafe_base64_decode")
    @patch("django.contrib.auth.views.UserModel._meta.pk.to_python")
    def test_get_user_validation_error(
        self,
        mock_to_python,
        mock_decode
    ):
        """
        Edge Case:
        PK conversion phát sinh ValidationError.
        """
        mock_decode.return_value = b"invalid_pk"

        mock_to_python.side_effect = ValidationError(
            "Invalid PK"
        )

        result = self.view.get_user(
            "bad_pk"
        )

        self.assertIsNone(result)

        mock_decode.assert_called_once_with(
            "bad_pk"
        )

        mock_to_python.assert_called_once_with(
            "invalid_pk"
        )


if __name__ == "__main__":
    unittest.main()