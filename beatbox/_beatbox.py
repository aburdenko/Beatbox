self.__ids)


class UndeleteRequest(DeleteRequest):
    def __init__(self, serverUrl, sessionId, headers, ids, iap_authentication=False):
        DeleteRequest.__init__(self, serverUrl, sessionId, headers, ids, "undelete")


class RetrieveRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, fields, sObjectType, ids, iap_authentication=False):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "retrieve")
        self.__fields = fields
        self.__sObjectType = sObjectType
        self.__ids = ids

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "fieldList", self.__fields)
        s.writeStringElement(_partnerNs, "sObjectType", self.__sObjectType)
        s.writeStringElement(_partnerNs, "ids", self.__ids)


class ResetPasswordRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, userId, iap_authentication=False):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "resetPassword")
        self.__userId = userId

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "userId", self.__userId)


class SetPasswordRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, userId, password, iap_authentication=False):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "setPassword")
        self.__userId = userId
        self.__password = password

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "userId", self.__userId)
        s.writeStringElement(_partnerNs, "password", self.__password)


class ConvertLeadRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, leadConverts, iap_authentication=False):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "convertLead")
        self.__leads = leadConverts

    def writeBody(self, s):
        self.writeDict(s, "leadConverts", self.__leads)


class DescribeSObjectsRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, sObjectTypes, iap_authentication=False):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "describeSObjects")
        self.__sObjectTypes = sObjectTypes

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "sObjectType", self.__sObjectTypes)


class DescribeLayoutRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, sObjectType, iap_authentication=False):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "describeLayout")
        self.__sObjectType = sObjectType

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "sObjectType", self.__sObjectType)


class DescribeQuickActionsRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, actions, iap_authentication=False):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "describeQuickActions")
        self.__actions = actions

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "action", self.__actions)


class DescribeAvailableQuickActionsRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, parentType, iap_authentication=False):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "describeAvailableQuickActions")
        self.__parentType = parentType

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "parentType", self.__parentType)


class PerformQuickActionsRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, actions, iap_authentication=False):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "performQuickActions")
        self.__actions = actions

    def writeBody(self, s):
        if (islst(self.__actions)):
            for action in self.__actions:
                self.writeQuckAction(s, action)
        else:
            self.writeQuickAction(s, self.__actions)

    def writeQuickAction(self, s, action):
        s.startElement(_partnerNs, "quickActions")
        s.writeStringElement(_partnerNs, "parentId", action.get("parentId"))
        s.writeStringElement(_partnerNs, "quickActionName", action["quickActionName"])
        self.writeSObjects(s, action["records"], "records")
        s.endElement()
