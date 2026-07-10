from urllib.parse import quote_plus, urlsplit, urlunsplit

import mongoengine
from django.conf import settings


def _normalize_mongodb_uri(uri: str) -> str:
    if '://' not in uri or '@' not in uri:
        return uri

    scheme, netloc, path, query, fragment = urlsplit(uri)
    if '@' not in netloc or ':' not in netloc.split('@', 1)[0]:
        return uri

    userinfo, hostinfo = netloc.rsplit('@', 1)
    username, password = userinfo.split(':', 1)
    if '%' not in password:
        password = quote_plus(password)

    return urlunsplit((scheme, f'{username}:{password}@{hostinfo}', path, query, fragment))


def connect_mongodb():
    mongoengine.connect(host=_normalize_mongodb_uri(settings.MONGODB_URI), alias='default')
