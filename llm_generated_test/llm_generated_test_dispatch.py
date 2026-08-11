import unittest
from unittest.mock import Mock, patch

from django.contrib.auth.views import LoginView
from django.http import HttpRequest, HttpResponse


class TestDispatch(unittest.TestCase):
    """
    Test suite bao phủ hàm dispatch() của LoginView.
    """

    def setUp(self):
        self.view = LoginView()
        self.view.redirect_authenticated_user = True

    def _build_request(self, is_authenticated=True, path="/login/"):
        """
        Tạo HttpRequest thật để tương thích với các Django decorator.
        """
        request = HttpRequest()

        user = Mock()
        user.is_authenticated = is_authenticated

        request.user = user
        request.path = path
        request.method = "GET"

        return request

    @patch("django.contrib.auth.views.HttpResponseRedirect")
    def test_dispatch_happy_path_redirect_authenticated_user(
        self,
        mock_redirect
    ):
        """
        Happy Path:
        User đã đăng nhập và được redirect tới URL khác path hiện tại.
        """
        request = self._build_request(
            is_authenticated=True,
            path="/login/"
        )

        self.view.request = request
        self.view.get_success_url = Mock(return_value="/home/")

        response = self.view.dispatch(request)

        mock_redirect.assert_called_once_with("/home/")

    def test_dispatch_redirect_loop_raises_error(self):
        """
        Edge Case:
        Nếu success URL trùng với request.path thì phải raise ValueError.
        """
        request = self._build_request(
            is_authenticated=True,
            path="/login/"
        )

        self.view.request = request
        self.view.get_success_url = Mock(return_value="/login/")

        with self.assertRaises(ValueError):
            self.view.dispatch(request)

    @patch("django.views.generic.edit.ProcessFormView.dispatch")
    def test_dispatch_user_not_authenticated_calls_super(
        self,
        mock_super_dispatch
    ):
        """
        Edge Case:
        User chưa đăng nhập thì gọi super().dispatch().
        """
        request = self._build_request(is_authenticated=False)

        self.view.request = request

        mock_response = HttpResponse("super_response")
        mock_super_dispatch.return_value = mock_response

        response = self.view.dispatch(request)

        self.assertIs(response, mock_response)
        mock_super_dispatch.assert_called_once_with(request)

    @patch("django.views.generic.edit.ProcessFormView.dispatch")
    def test_dispatch_redirect_flag_disabled_calls_super(
        self,
        mock_super_dispatch
    ):
        """
        Edge Case:
        redirect_authenticated_user = False
        thì gọi super().dispatch().
        """
        self.view.redirect_authenticated_user = False

        request = self._build_request(is_authenticated=True)

        self.view.request = request

        mock_response = HttpResponse("super_response")
        mock_super_dispatch.return_value = mock_response

        response = self.view.dispatch(request)

        self.assertIs(response, mock_response)
        mock_super_dispatch.assert_called_once_with(request)


if __name__ == "__main__":
    unittest.main()