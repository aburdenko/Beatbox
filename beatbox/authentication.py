from beatbox._soap import SoapEnvelope, _partnerNs


class LoginRequest(SoapEnvelope):
    def __init__(self, serverUrl, username, password):
        SoapEnvelope.__init__(self, serverUrl, "login")
        self.__username = username
        self.__password = password

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "username", self.__username)
        s.writeStringElement(_partnerNs, "password", self.__password)


class PortalLoginRequest(LoginRequest):
    def __init__(self, serverUrl, username, password, orgId, portalId):
        LoginRequest.__init__(self, serverUrl, username, password)
        self.__orgId = orgId
        self.__portalId = portalId

    def writeHeaders(self, s):
        s.startElement(_partnerNs, "LoginScopeHeader")
        s.writeStringElement(_partnerNs, "organizationId", self.__orgId)
        if (not (self.__portalId is None or self.__portalId == "")):
            s.writeStringElement(_partnerNs, "portalId", self.__portalId)
        s.endElement()
