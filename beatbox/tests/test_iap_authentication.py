import unittest
from unittest.mock import patch

from beatbox import Client, _beatbox


class TestIAPAuthentication(unittest.TestCase):

    @patch("beatbox._beatbox.verify_iap_jwt")
    def test_successful_iap_authentication(self, mock_verify_jwt):
        mock_verify_jwt.return_value = {"email": "test@example.com"}  # Mock a valid JWT payload

        client = Client(iap_authentication=True)
        client.headers["X-Goog-IAP-JWT-Assertion"] = "valid_jwt"  # Dummy JWT

        #  Create a dummy AuthenticatedRequest to test the header writing
        auth_request = _beatbox.AuthenticatedRequest(
            serverUrl="https://test.salesforce.com",
            sessionId=None,  # Session ID should be ignored with IAP
            headers=client.headers,
            operationName="testOperation",
            iap_authentication=True
        )
        
        # Check that the session header is set to "IAP_AUTHENTICATED"
        #  (This might need to be adjusted depending on how Beatbox handles the session header
        #   when IAP auth is enabled - e.g. if it skips the header entirely)
        writer = _beatbox.SoapWriter()
        auth_request.writeHeaders(writer)
        envelope = writer.endDocument().decode()
        self.assertIn("<sessionId>IAP_AUTHENTICATED</sessionId>", envelope)
        
        #  Add more assertions as needed to verify the behavior of your code

        mock_verify_jwt.assert_called_once_with("valid_jwt")


    @patch("beatbox._beatbox.verify_iap_jwt")
    def test_failed_iap_authentication_invalid_jwt(self, mock_verify_jwt):
        mock_verify_jwt.return_value = None  # Mock an invalid JWT

        client = Client(iap_authentication=True)
        client.headers["X-Goog-IAP-JWT-Assertion"] = "invalid_jwt"  # Dummy invalid JWT

        # Create a dummy AuthenticatedRequest
        auth_request = _beatbox.AuthenticatedRequest(
            serverUrl="https://test.salesforce.com",
            sessionId=None,
            headers=client.headers,
            operationName="testOperation",
            iap_authentication=True
        )

        # Check that no session header is added, indicating failed auth
        writer = _beatbox.SoapWriter()
        auth_request.writeHeaders(writer)
        envelope = writer.endDocument().decode()
        self.assertNotIn("<sessionId>", envelope)

        mock_verify_jwt.assert_called_once_with("invalid_jwt")
        

    def test_iap_authentication_disabled(self):
        client = Client(iap_authentication=False)
        #  Set a dummy session ID, as this is expected when IAP is disabled
        client.sessionId = "test_session_id"

        #  Create a dummy AuthenticatedRequest
        auth_request = _beatbox.AuthenticatedRequest(
            serverUrl="https://test.salesforce.com",
            sessionId=client.sessionId,
            headers=client.headers,
            operationName="testOperation",
            iap_authentication=False
        )
        
        # Check that the correct session ID is used
        writer = _beatbox.SoapWriter()
        auth_request.writeHeaders(writer)
        envelope = writer.endDocument().decode()
        self.assertIn(f"<sessionId>{client.sessionId}</sessionId>", envelope)


if __name__ == "__main__":
    unittest.main()
