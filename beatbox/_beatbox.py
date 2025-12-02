"""beatbox: Makes the salesforce.com SOAP API easily accessible."""
# The name of module is "_beatbox" because the same name in the package
# "beatbox" would be problematic.
from __future__ import print_function

import beatbox
from beatbox.six import urlparse, xrange
from beatbox import xmltramp
from beatbox.xmltramp import islst

from beatbox._soap import (
    BeatBoxXmlGenerator, XmlWriter, SoapFaultError, SoapWriter, SoapEnvelope,
    makeConnection, _partnerNs, _sobjectNs, _envNs, _noAttrs,
    _tPartnerNS, _tSObjectNS, _tSoapNS, __version__
)
from beatbox.authentication import LoginRequest, PortalLoginRequest

__author__ = "Simon Fell"
__credits__ = "Mad shouts to the sforce possie"
__copyright__ = "(C) 2006-2015 Simon Fell. GNU GPL 2."

class Client(object):
    """The main sforce client proxy class."""
    def __init__(self):
        self.batchSize = 500
        self.serverUrl = "https://login.salesforce.com/services/Soap/u/36.0"
        self.__conn = None
        self.timeout = 15
        self.headers = {}

    def __del__(self):
        if self.__conn:
            self.__conn.close()

    def login(self, username, password):
        """"Login.  returns the loginResult structure"""
        lr = LoginRequest(self.serverUrl, username, password).post()
        self.useSession(str(lr[_tPartnerNS.sessionId]), str(lr[_tPartnerNS.serverUrl]))
        return lr

    def portalLogin(self, username, password, orgId, portalId):
        """Perform a portal login.

        orgId is always needed, portalId is needed for new style portals
        is not required for the old self service portal
        for the self service portal, only the login request will work, self service users don't
        get API access, for new portals, the users should have API acesss, and can call the rest
        of the API.
        """
        lr = PortalLoginRequest(self.serverUrl, username, password, orgId, portalId).post()
        self.useSession(str(lr[_tPartnerNS.sessionId]), str(lr[_tPartnerNS.serverUrl]))
        return lr

    def useSession(self, sessionId, serverUrl):
        """Initialize from an existing sessionId & serverUrl

        Useful if we're being launched via a custom link
        """
        self.sessionId = sessionId
        self.__serverUrl = serverUrl
        (scheme, host, path, params, query, frag) = urlparse(self.__serverUrl)
        self.__conn = makeConnection(scheme, host)

    def logout(self):
        """Calls logout which invalidates the current sessionId.

        In general its better to not call this and just let the sessions expire on their own.
        """
        return LogoutRequest(self.__serverUrl, self.sessionId, self.headers).post(self.__conn, True)

    def query(self, soql):
        """Set the batchSize property on the Client instance to change the batchsize for query/queryMore."""
        return QueryRequest(self.__serverUrl, self.sessionId, self.headers, self.batchSize, soql).post(self.__conn)

    def queryAll(self, soql):
        """Query include deleted and archived rows."""
        return QueryRequest(self.__serverUrl, self.sessionId, self.headers, self.batchSize, soql, "queryAll").post(self.__conn)

    def queryMore(self, queryLocator):
        return QueryMoreRequest(self.__serverUrl, self.sessionId, self.headers, self.batchSize, queryLocator).post(self.__conn)

    def search(self, sosl):
        return SearchRequest(self.__serverUrl, self.sessionId, self.headers, sosl).post(self.__conn)

    def getUpdated(self, sObjectType, start, end):
        return GetUpdatedRequest(self.__serverUrl, self.sessionId, self.headers, sObjectType, start, end).post(self.__conn)

    def getDeleted(self, sObjectType, start, end):
        return GetDeletedRequest(self.__serverUrl, self.sessionId, self.headers, sObjectType, start, end).post(self.__conn)

    def retrieve(self, fields, sObjectType, ids):
        """ids can be 1 or a list, returns a single save result or a list"""
        return RetrieveRequest(self.__serverUrl, self.sessionId, self.headers, fields, sObjectType, ids).post(self.__conn)

    def create(self, sObjects):
        """sObjects can be 1 or a list, returns a single save result or a list"""
        return CreateRequest(self.__serverUrl, self.sessionId, self.headers, sObjects).post(self.__conn)

    def update(self, sObjects):
        """sObjects can be 1 or a list, returns a single save result or a list"""
        return UpdateRequest(self.__serverUrl, self.sessionId, self.headers, sObjects).post(self.__conn)

    def upsert(self, externalIdName, sObjects):
        """sObjects can be 1 or a list, returns a single upsert result or a list"""
        return UpsertRequest(self.__serverUrl, self.sessionId, self.headers, externalIdName, sObjects).post(self.__conn)

    def delete(self, ids):
        """ids can be 1 or a list, returns a single delete result or a list"""
        return DeleteRequest(self.__serverUrl, self.sessionId, self.headers, ids).post(self.__conn)

    def undelete(self, ids):
        """ids can be 1 or a list, returns a single delete result or a list"""
        return UndeleteRequest(self.__serverUrl, self.sessionId, self.headers, ids).post(self.__conn)

    def convertLead(self, leadConverts):
        """
        leadConverts can be 1 or a list of dictionaries, each dictionary should be filled out as per
        the LeadConvert type in the WSDL.
          <element name="accountId"              type="tns:ID" nillable="true"/>
          <element name="contactId"              type="tns:ID" nillable="true"/>
          <element name="convertedStatus"        type="xsd:string"/>
          <element name="doNotCreateOpportunity" type="xsd:boolean"/>
          <element name="leadId"                 type="tns:ID"/>
          <element name="opportunityName"        type="xsd:string" nillable="true"/>
          <element name="overwriteLeadSource"    type="xsd:boolean"/>
          <element name="ownerId"                type="tns:ID"     nillable="true"/>
          <element name="sendNotificationEmail"  type="xsd:boolean"/>
        """
        return ConvertLeadRequest(self.__serverUrl, self.sessionId, self.headers, leadConverts).post(self.__conn)

    def describeSObjects(self, sObjectTypes):
        """sObjectTypes can be 1 or a list, returns a single describe result or a list of them"""
        return DescribeSObjectsRequest(self.__serverUrl, self.sessionId, self.headers, sObjectTypes).post(self.__conn)

    def describeGlobal(self):
        return AuthenticatedRequest(self.__serverUrl, self.sessionId, self.headers, "describeGlobal").post(self.__conn)

    def describeLayout(self, sObjectType):
        return DescribeLayoutRequest(self.__serverUrl, self.sessionId, self.headers, sObjectType).post(self.__conn)

    def describeTabs(self):
        return AuthenticatedRequest(self.__serverUrl, self.sessionId, self.headers, "describeTabs").post(self.__conn, True)

    def describeSearchScopeOrder(self):
        return AuthenticatedRequest(self.__serverUrl, self.sessionId, self.headers, "describeSearchScopeOrder"
                                    ).post(self.__conn, True)

    def describeQuickActions(self, actions):
        return DescribeQuickActionsRequest(self.__serverUrl, self.sessionId, self.headers, actions).post(self.__conn, True)

    def describeAvailableQuickActions(self, parentType=None):
        return DescribeAvailableQuickActionsRequest(self.__serverUrl, self.sessionId, self.headers, parentType
                                                    ).post(self.__conn, True)

    def performQuickActions(self, actions):
        return PerformQuickActionsRequest(self.__serverUrl, self.sessionId, self.headers, actions).post(self.__conn, True)

    def getServerTimestamp(self):
        return str(AuthenticatedRequest(self.__serverUrl, self.sessionId, self.headers, "getServerTimestamp"
                                        ).post(self.__conn)[_tPartnerNS.timestamp])

    def resetPassword(self, userId):
        return ResetPasswordRequest(self.__serverUrl, self.sessionId, self.headers, userId).post(self.__conn)

    def setPassword(self, userId, password):
        SetPasswordRequest(self.__serverUrl, self.sessionId, self.headers, userId, password).post(self.__conn)

    def getUserInfo(self):
        return AuthenticatedRequest(self.__serverUrl, self.sessionId, self.headers, "getUserInfo").post(self.__conn)

    @property
    def iterclient(self):
        """Easy access to IterClient methods"""
        client = IterClient()
        vars(client).update(vars(self))
        return client


class IterClient(Client):

    def __init__(self):
        super(IterClient, self).__init__()

    def gatherRecords(self, queryHandle):
        while 1:
            for elem in queryHandle[_tPartnerNS.records:]:
                yield elem
            if str(queryHandle[_tPartnerNS.done]) == 'true':
                break
            else:
                queryHandle = self.queryMore(queryHandle.queryLocator)

    def chunkRequests(self, collection, chunkLength=None):
        if not islst(collection):
            yield [collection]
        else:
            if chunkLength is None:
                chunkLength = self.batchSize
            for i in xrange(0, len(collection), chunkLength):
                yield collection[i:i + chunkLength]

    def query(self, soql):
        return self.gatherRecords(super(IterClient, self).query(soql))

    def queryAll(self, soql):
        return self.gatherRecords(super(IterClient, self).queryAll(soql))

    def retrieve(self, fields, sObjectType, ids, chunkLength=None):
        """ids can be 1 or a list, returns a single save result or a list"""
        for chunk in self.chunkRequests(ids, chunkLength=chunkLength):
            if len(chunk) == 1:
                responses = [super(IterClient, self).retrieve(fields, sObjectType, chunk)]
            else:
                responses = super(IterClient, self).retrieve(fields, sObjectType, chunk)
            for response in responses:
                yield response

    def create(self, sObjects, chunkLength=None):
        for chunk in self.chunkRequests(sObjects, chunkLength=chunkLength):
            if len(chunk) == 1:
                responses = [super(IterClient, self).create(chunk)]
            else:
                responses = super(IterClient, self).create(chunk)
            for response in responses:
                yield response

    def update(self, sObjects, chunkLength=None):
        for chunk in self.chunkRequests(sObjects, chunkLength=chunkLength):
            if len(chunk) == 1:
                responses = [super(IterClient, self).update(chunk)]
            else:
                responses = super(IterClient, self).update(chunk)
            for response in responses:
                yield response

    def upsert(self, externalIdName, sObjects, chunkLength=None):
        for chunk in self.chunkRequests(sObjects, chunkLength=chunkLength):
            if len(chunk) == 1:
                responses = [super(IterClient, self).upsert(externalIdName, chunk)]
            else:
                responses = super(IterClient, self).upsert(externalIdName, chunk)

            for response in responses:
                yield response

    def delete(self, ids, chunkLength=None):
        for chunk in self.chunkRequests(ids, chunkLength=chunkLength):
            if len(chunk) == 1:
                responses = [super(IterClient, self).delete(chunk)]
            else:
                responses = super(IterClient, self).delete(chunk)
            for response in responses:
                yield response

    def undelete(self, ids, chunkLength=None):
        for chunk in self.chunkRequests(ids, chunkLength=chunkLength):
            if len(chunk) == 1:
                responses = [super(IterClient, self).undelete(chunk)]
            else:
                responses = super(IterClient, self).undelete(chunk)
            for response in responses:
                yield response


# === End of public interface ===

# (everything below is private, even without leading underscore)

# classes for writing XML output (used by SoapEnvelope)

class AuthenticatedRequest(SoapEnvelope):
    """Base class for all methods that require an autheticated request."""
    def __init__(self, serverUrl, sessionId, headers, operationName):
        SoapEnvelope.__init__(self, serverUrl, operationName)
        self.sessionId = sessionId
        self.headers = headers

    def writeHeaders(self, s):
        s.startElement(_partnerNs, "SessionHeader")
        s.writeStringElement(_partnerNs, "sessionId", self.sessionId)
        s.endElement()
        for headerName, headerFields in self.headers.items():
            s.startElement(_partnerNs, headerName)
            for key, value in headerFields.items():
                s.writeStringElement(_partnerNs, key, value)
            s.endElement()

    def writeDict(self, s, elemName, d):
        if islst(d):
            for o in d:
                self.writeDict(s, elemName, o)
        else:
            s.startElement(_partnerNs, elemName)
            for fn in d.keys():
                if (isinstance(d[fn], dict)):
                    self.writeDict(s, d[fn], fn)
                else:
                    s.writeStringElement(_sobjectNs, fn, d[fn])
            s.endElement()

    def writeSObjects(self, s, sObjects, elemName="sObjects"):
        if islst(sObjects):
            for o in sObjects:
                self.writeSObjects(s, o, elemName)
        else:
            s.startElement(_partnerNs, elemName)
            # type has to go first
            s.writeStringElement(_sobjectNs, "type", sObjects['type'])
            for fn in sObjects.keys():
                if (fn != 'type'):
                    if (isinstance(sObjects[fn], dict)):
                        self.writeSObjects(s, sObjects[fn], fn)
                    else:
                        s.writeStringElement(_sobjectNs, fn, sObjects[fn])
            s.endElement()


class LogoutRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "logout")


class QueryOptionsRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, batchSize, operationName):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, operationName)
        self.batchSize = batchSize

    def writeHeaders(self, s):
        AuthenticatedRequest.writeHeaders(self, s)
        s.startElement(_partnerNs, "QueryOptions")
        s.writeStringElement(_partnerNs, "batchSize", self.batchSize)
        s.endElement()


class QueryRequest(QueryOptionsRequest):
    def __init__(self, serverUrl, sessionId, headers, batchSize, soql, operationName="query"):
        QueryOptionsRequest.__init__(self, serverUrl, sessionId, headers, batchSize, operationName)
        self.__query = soql

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "queryString", self.__query)


class QueryMoreRequest(QueryOptionsRequest):
    def __init__(self, serverUrl, sessionId, headers, batchSize, queryLocator):
        QueryOptionsRequest.__init__(self, serverUrl, sessionId, headers, batchSize, "queryMore")
        self.__queryLocator = queryLocator

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "queryLocator", self.__queryLocator)


class SearchRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, sosl):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "search")
        self.__query = sosl

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "searchString", self.__query)


class GetUpdatedRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, sObjectType, start, end, operationName="getUpdated"):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, operationName)
        self.__sObjectType = sObjectType
        self.__start = start
        self.__end = end

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "sObjectType", self.__sObjectType)
        s.writeStringElement(_partnerNs, "startDate", self.__start)
        s.writeStringElement(_partnerNs, "endDate", self.__end)


class GetDeletedRequest(GetUpdatedRequest):
    def __init__(self, serverUrl, sessionId, headers, sObjectType, start, end):
        GetUpdatedRequest.__init__(self, serverUrl, sessionId, headers, sObjectType, start, end, "getDeleted")


class UpsertRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, externalIdName, sObjects):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "upsert")
        self.__externalIdName = externalIdName
        self.__sObjects = sObjects

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "externalIDFieldName", self.__externalIdName)
        self.writeSObjects(s, self.__sObjects)


class UpdateRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, sObjects, operationName="update"):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, operationName)
        self.__sObjects = sObjects

    def writeBody(self, s):
        self.writeSObjects(s, self.__sObjects)


class CreateRequest(UpdateRequest):
    def __init__(self, serverUrl, sessionId, headers, sObjects):
        UpdateRequest.__init__(self, serverUrl, sessionId, headers, sObjects, "create")


class DeleteRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, ids, operationName="delete"):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, operationName)
        self.__ids = ids

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "id", self.__ids)


class UndeleteRequest(DeleteRequest):
    def __init__(self, serverUrl, sessionId, headers, ids):
        DeleteRequest.__init__(self, serverUrl, sessionId, headers, ids, "undelete")


class RetrieveRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, fields, sObjectType, ids):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "retrieve")
        self.__fields = fields
        self.__sObjectType = sObjectType
        self.__ids = ids

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "fieldList", self.__fields)
        s.writeStringElement(_partnerNs, "sObjectType", self.__sObjectType)
        s.writeStringElement(_partnerNs, "ids", self.__ids)


class ResetPasswordRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, userId):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "resetPassword")
        self.__userId = userId

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "userId", self.__userId)


class SetPasswordRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, userId, password):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "setPassword")
        self.__userId = userId
        self.__password = password

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "userId", self.__userId)
        s.writeStringElement(_partnerNs, "password", self.__password)


class ConvertLeadRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, leadConverts):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "convertLead")
        self.__leads = leadConverts

    def writeBody(self, s):
        self.writeDict(s, "leadConverts", self.__leads)


class DescribeSObjectsRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, sObjectTypes):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "describeSObjects")
        self.__sObjectTypes = sObjectTypes

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "sObjectType", self.__sObjectTypes)


class DescribeLayoutRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, sObjectType):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "describeLayout")
        self.__sObjectType = sObjectType

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "sObjectType", self.__sObjectType)


class DescribeQuickActionsRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, actions):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "describeQuickActions")
        self.__actions = actions

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "action", self.__actions)


class DescribeAvailableQuickActionsRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, parentType):
        AuthenticatedRequest.__init__(self, serverUrl, sessionId, headers, "describeAvailableQuickActions")
        self.__parentType = parentType

    def writeBody(self, s):
        s.writeStringElement(_partnerNs, "parentType", self.__parentType)


class PerformQuickActionsRequest(AuthenticatedRequest):
    def __init__(self, serverUrl, sessionId, headers, actions):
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
