"""마켓플레이스(리셀러) API 34종 요청 규약 테스트 (HTTP mock 기반, 네트워크 없음).

메서드마다 HTTP 메서드 · 경로 · 쿼리 · 본문 · 헤더를 고정한다.
  · GET · DELETE 는 본문 없음, None · 빈 문자열 · 빈 list 인 쿼리는 뺀다
  · 본문은 넘긴 인자만 — 넘기지 않은 인자는 빠지고 None 은 null 로 간다
  · 경로 id · 필수값(provider_id · app_id · target)이 None · 빈(공백뿐인) 문자열이면 요청 없이 ValueError
  · 웹훅 url 은 None 만 ValueError, 빈 문자열은 「끄기」로 보낸다
  · Content-Disposition 파일명 — filename*(charset'lang'value) 우선, 따옴표 안의 ; 는 파일명의 일부
  · 서류 내려받기는 bytes + content_type + filename, 2xx 라도 JSON 이면 오류 dict(error_code 없으면 -100)
  · 테스트 삭제는 빈 본문 200 을 성공으로
"""
import base64
import json

import pytest
import requests

from bootpay_backend.rest_client import BootpayBackend

BASE = 'https://dev-api.bootpay.co.kr/v2/'
BASIC = 'Basic ' + base64.b64encode(b'ck:sk').decode()
_NO_BODY = object()


class _Response:
    def __init__(self, status_code=200, body=None, content=None, headers=None):
        self.status_code = status_code
        self.headers = headers if headers is not None else {'Content-Type': 'application/json'}
        if content is not None:
            self.content = content
        else:
            self.content = b'' if body is None else json.dumps(body).encode()

    @property
    def ok(self):
        return 200 <= self.status_code < 400

    @property
    def text(self):
        return self.content.decode('utf-8', 'replace')

    def json(self):
        return json.loads(self.content)


@pytest.fixture
def mock(monkeypatch):
    state = {'calls': [], 'next': None}

    def make(method):
        def fake(url, json=_NO_BODY, headers=None, params=None):
            state['calls'].append({'method': method, 'url': url, 'json': json, 'headers': headers or {},
                                   'params': params or {}})
            response = state['next'] or _Response(body={'ok': True})
            state['next'] = None
            return response
        return fake

    for method in ['get', 'post', 'put', 'patch', 'delete']:
        monkeypatch.setattr(f'requests.{method}', make(method))
    state['client'] = BootpayBackend(client_key='ck', secret_key='sk', mode='development')
    return state


def check(mock, name, call, method, path, query='', body=_NO_BODY):
    result = call(mock['client'])
    req = mock['calls'][-1]
    assert req['method'] == method, name
    assert req['url'] == BASE + path, name
    full = requests.Request('GET', req['url'], params=req['params']).prepare().url
    actual_query = full.split('?', 1)[1] if '?' in full else ''
    assert actual_query == query, f'{name}: query {actual_query!r}'
    if method in ('get', 'delete'):
        assert req['json'] is _NO_BODY, f'{name}: GET/DELETE 는 본문 없음'
    else:
        expected = None if body is _NO_BODY else body
        assert req['json'] == expected, f'{name}: body {req["json"]!r}'
    assert req['headers']['Authorization'] == BASIC, name
    return req, result


RESOURCES = [{'pg': 'nicepay', 'method': 'card', 'sandbox': False, 'resource': {'mid': 'm', 'mkey': 'k'}}]
AGREEMENTS = [{'code': 'pg_terms', 'version': 3, 'agreed_at': '2026-12-01T10:00:00+09:00', 'ip': '1.2.3.4'}]


def test_sellers(mock):
    check(mock, 'create_seller', lambda c: c.create_seller(
        primary_key='pk_1', company_name='상점', email='a@b.com', project={'name': '프로젝트', 'real': '실물'},
        resources=RESOURCES), 'post', 'reseller/seller',
        body={'primary_key': 'pk_1', 'company_name': '상점', 'email': 'a@b.com',
              'project': {'name': '프로젝트', 'real': '실물'}, 'resources': RESOURCES})
    check(mock, 'list_sellers', lambda c: c.list_sellers(page=2, limit=50), 'get', 'reseller/seller', 'page=2&limit=50')
    check(mock, 'list_sellers', lambda c: c.list_sellers(), 'get', 'reseller/seller')
    check(mock, 'lookup_seller', lambda c: c.lookup_seller('prov_1'), 'get', 'reseller/seller/prov_1')
    # None 은 null 로(값 비우기), 넘기지 않은 인자는 빠진다
    check(mock, 'update_seller', lambda c: c.update_seller('prov_1', homepage='https://x.kr', biz_tel=None, zip=''),
          'put', 'reseller/seller/prov_1', body={'homepage': 'https://x.kr', 'biz_tel': None, 'zip': ''})
    check(mock, 'lookup_reseller_me', lambda c: c.lookup_reseller_me(), 'get', 'reseller/me')


def test_apps(mock):
    check(mock, 'list_seller_apps', lambda c: c.list_seller_apps('prov_1', limit=None),
          'get', 'reseller/seller/app', 'provider_id=prov_1')
    check(mock, 'lookup_seller_app', lambda c: c.lookup_seller_app('app_1'), 'get', 'reseller/seller/app/app_1')
    # real 을 넘기지 않으면 보내지 않는다 (서버 기본 비실물)
    check(mock, 'create_seller_app', lambda c: c.create_seller_app('prov_1', name='두번째'),
          'post', 'reseller/seller/app', body={'provider_id': 'prov_1', 'name': '두번째'})
    check(mock, 'retry_seller_app_commerce', lambda c: c.retry_seller_app_commerce('app_1'),
          'put', 'reseller/seller/app/commerce/app_1', body=None)
    check(mock, 'member_invite', lambda c: c.member_invite('app_1', 'm@b.com', provider_level='none'),
          'post', 'reseller/invite', body={'app_id': 'app_1', 'email': 'm@b.com', 'provider_level': 'none'})


def test_commerce_webhook(mock):
    check(mock, 'lookup_commerce_webhook', lambda c: c.lookup_commerce_webhook('app_1'),
          'get', 'reseller/seller/app/commerce/app_1/webhook')
    # url 빈 문자열(끄기)도 그대로 보낸다
    check(mock, 'update_commerce_webhook', lambda c: c.update_commerce_webhook('app_1', ''),
          'put', 'reseller/seller/app/commerce/app_1/webhook', body={'url': ''})
    check(mock, 'update_commerce_webhook', lambda c: c.update_commerce_webhook('app_1', 'https://h.kr', events=['order.done']),
          'put', 'reseller/seller/app/commerce/app_1/webhook', body={'url': 'https://h.kr', 'events': ['order.done']})


def test_payment(mock):
    check(mock, 'list_seller_app_payment_methods', lambda c: c.list_seller_app_payment_methods('app_1'),
          'get', 'reseller/seller/app/app_1/payment-methods')
    check(mock, 'list_pgs', lambda c: c.list_pgs(pg='nicepay'), 'get', 'reseller/pgs', 'pg=nicepay')
    check(mock, 'list_pgs', lambda c: c.list_pgs(), 'get', 'reseller/pgs')
    check(mock, 'update_seller_app_payment_lock', lambda c: c.update_seller_app_payment_lock('app_1', False),
          'put', 'reseller/seller/app/app_1/payment-lock', body={'locked': False})
    check(mock, 'lookup_reseller_billing', lambda c: c.lookup_reseller_billing(s_at='2026-11-01', e_at='2026-11-30', page=1, limit=20),
          'get', 'reseller/billing', 's_at=2026-11-01&e_at=2026-11-30&page=1&limit=20')
    patch_resources = [{'pg': 'nicepay', 'method': 'card', 'status': 'off'}]
    check(mock, 'update_seller_payment_resources', lambda c: c.update_seller_payment_resources('app_1', patch_resources),
          'patch', 'reseller/seller/app/resource/app_1', body={'resources': patch_resources})


def test_keys(mock):
    check(mock, 'list_seller_app_key_chains', lambda c: c.list_seller_app_key_chains('app_1'),
          'get', 'reseller/seller/app/key-chain/app_1')
    check(mock, 'create_seller_app_key_chain', lambda c: c.create_seller_app_key_chain('app_1', 'pg', 'k1', api_scopes=['s1']),
          'post', 'reseller/seller/app/key-chain', body={'app_id': 'app_1', 'target': 'pg', 'name': 'k1', 'api_scopes': ['s1']})
    check(mock, 'revoke_seller_app_key_chain', lambda c: c.revoke_seller_app_key_chain('kc_1', 'app_1', 'commerce'),
          'delete', 'reseller/seller/app/key-chain/kc_1', 'app_id=app_1&target=commerce')
    check(mock, 'list_key_chain_scopes', lambda c: c.list_key_chain_scopes('commerce'), 'get', 'reseller/scopes', 'target=commerce')
    check(mock, 'reissue_seller_app_keys', lambda c: c.reissue_seller_app_keys('app_1', 'pg'),
          'post', 'reseller/seller/app/keys/reissue', body={'app_id': 'app_1', 'target': 'pg'})


def test_onboarding(mock):
    check(mock, 'create_onboarding_session', lambda c: c.create_onboarding_session(
        'prov_1', 'pg_join', allowed_pgs=['nicepay'], prefill={'company_name': '상점'}, locked=['company_name']),
        'post', 'reseller/seller/prov_1/onboarding/session',
        body={'kind': 'pg_join', 'allowed_pgs': ['nicepay'], 'prefill': {'company_name': '상점'}, 'locked': ['company_name']})
    check(mock, 'list_seller_onboardings', lambda c: c.list_seller_onboardings('prov_1'), 'get', 'reseller/seller/prov_1/onboarding')
    check(mock, 'list_seller_onboardings', lambda c: c.list_seller_onboardings('prov_1', onboarding_id='ob_1'),
          'get', 'reseller/seller/prov_1/onboarding', 'onboarding_id=ob_1')

    form = {'pg_alias': 'nicepay', 'agreements': AGREEMENTS, 'company_name': '상점', 'seller_type': 3, 'bank_code': '088'}
    req, _ = check(mock, 'submit_seller_onboarding', lambda c: c.submit_seller_onboarding(
        'prov_1', 'nicepay', AGREEMENTS, idempotency_key='idem-1', company_name='상점', seller_type=3, bank_code='088'),
        'post', 'reseller/seller/prov_1/onboarding', body=form)
    assert req['headers']['Idempotency-Key'] == 'idem-1'
    req, _ = check(mock, 'submit_seller_onboarding', lambda c: c.submit_seller_onboarding(
        'prov_1', 'nicepay', AGREEMENTS, company_name='상점', seller_type=3, bank_code='088'),
        'post', 'reseller/seller/prov_1/onboarding', body=form)
    assert 'Idempotency-Key' not in req['headers']

    check(mock, 'update_seller_onboarding', lambda c: c.update_seller_onboarding(
        'prov_1', 'ob_1', AGREEMENTS, remove_business_license=True),
        'put', 'reseller/seller/prov_1/onboarding/ob_1', body={'agreements': AGREEMENTS, 'remove_business_license': True})
    check(mock, 'create_seller_file_grant', lambda c: c.create_seller_file_grant('prov_1', 'business_license'),
          'post', 'reseller/seller/prov_1/files/grant', body={'kind': 'business_license'})
    check(mock, 'list_agreements', lambda c: c.list_agreements(codes=['pg_terms', 'privacy_third_party']),
          'get', 'reseller/agreements', 'codes=pg_terms%2Cprivacy_third_party')
    check(mock, 'list_agreements', lambda c: c.list_agreements(), 'get', 'reseller/agreements')
    check(mock, 'list_onboarding_documents', lambda c: c.list_onboarding_documents('prov_1', 'ob_1'),
          'get', 'reseller/seller/prov_1/onboarding/ob_1/documents')


def test_download_onboarding_document(mock):
    mock['next'] = _Response(content=b'%PDF-1.4 test', headers={
        'Content-Type': 'application/pdf', 'Content-Disposition': 'inline; filename="license.pdf"'})
    req, result = check(mock, 'download_onboarding_document',
                        lambda c: c.download_onboarding_document('prov_1', 'ob_1', 'business_license'),
                        'get', 'reseller/seller/prov_1/onboarding/ob_1/documents/business_license')
    assert req['headers']['Accept'] == '*/*'
    assert result == {'data': b'%PDF-1.4 test', 'content_type': 'application/pdf', 'filename': 'license.pdf'}

    # 실패는 다른 메서드처럼 오류 dict
    mock['next'] = _Response(status_code=404, body={'error_code': 2224, 'message': '사업자등록증이 없습니다'})
    result = mock['client'].download_onboarding_document('prov_1', 'ob_1', 'business_license')
    assert result == {'error_code': 2224, 'message': '사업자등록증이 없습니다'}


def test_download_json_on_2xx_is_error(mock):
    # error_code 가 없어도 JSON 이면 파일이 아니다 — 오류 dict 로, error_code 는 -100
    mock['next'] = _Response(body={'message': '준비 중', 'retry_after': 3}, headers={'Content-Type': 'application/json; charset=utf-8'})
    result = mock['client'].download_onboarding_document('prov_1', 'ob_1', 'business_license')
    assert result == {'error_code': -100, 'message': '준비 중', 'retry_after': 3}
    # 오류 상태(4xx)의 JSON 본문에 error_code 가 없어도 -100
    mock['next'] = _Response(status_code=403, body={'message': '권한 없음'})
    result = mock['client'].download_onboarding_document('prov_1', 'ob_1', 'business_license')
    assert result == {'error_code': -100, 'message': '권한 없음'}
    mock['next'] = _Response(body={'error_code': 2224, 'message': '없음'}, headers={'Content-Type': 'application/json'})
    result = mock['client'].download_onboarding_document('prov_1', 'ob_1', 'business_license')
    assert result == {'error_code': 2224, 'message': '없음'}
    mock['next'] = _Response(body=['x'], headers={'Content-Type': 'application/json'})
    result = mock['client'].download_onboarding_document('prov_1', 'ob_1', 'business_license')
    assert result == {'error_code': -100, 'message': '["x"]'}
    mock['next'] = _Response(content=b'not json', headers={'Content-Type': 'application/json'})
    result = mock['client'].download_onboarding_document('prov_1', 'ob_1', 'business_license')
    assert result == {'error_code': -100, 'message': 'not json'}
    mock['next'] = _Response(content=b'', headers={'Content-Type': 'application/json'})
    result = mock['client'].download_onboarding_document('prov_1', 'ob_1', 'business_license')
    assert result['error_code'] == -100


def test_query_drops_empty_values(mock):
    check(mock, 'list_sellers', lambda c: c.list_sellers(page='', limit=10), 'get', 'reseller/seller', 'limit=10')
    check(mock, 'list_agreements', lambda c: c.list_agreements(codes=[]), 'get', 'reseller/agreements')
    check(mock, 'list_agreements', lambda c: c.list_agreements(codes=''), 'get', 'reseller/agreements')
    check(mock, 'list_seller_onboardings', lambda c: c.list_seller_onboardings('prov_1', onboarding_id=''),
          'get', 'reseller/seller/prov_1/onboarding')


@pytest.mark.parametrize('call', [
    lambda c: c.list_seller_apps(None),
    lambda c: c.revoke_seller_app_key_chain('kc_1', None, 'pg'),
    lambda c: c.revoke_seller_app_key_chain('kc_1', 'app_1', None),
    lambda c: c.list_key_chain_scopes(None),
    lambda c: c.reissue_seller_app_keys(None, 'pg'),
    lambda c: c.reissue_seller_app_keys('app_1', None),
    lambda c: c.update_commerce_webhook('app_1', None),
    lambda c: c.update_reseller_webhook(None, events=[]),
    lambda c: c.list_seller_apps(''),
    lambda c: c.list_seller_apps('  '),
    lambda c: c.revoke_seller_app_key_chain('k1', '', 'pg'),
    lambda c: c.revoke_seller_app_key_chain('k1', 'app_1', ' '),
    lambda c: c.list_key_chain_scopes(''),
    lambda c: c.reissue_seller_app_keys('\n', 'pg'),
    lambda c: c.reissue_seller_app_keys('app_1', ''),
])
def test_required_values(mock, call):
    with pytest.raises(ValueError):
        call(mock['client'])
    assert mock['calls'] == []


def test_extra_headers_do_not_override_defaults(mock):
    mock['client']._reseller_request('get', 'reseller/me', headers={'Authorization': 'Bearer x', 'X-Extra': '1'})
    req = mock['calls'][-1]
    assert req['headers']['Authorization'] == BASIC
    assert req['headers']['X-Extra'] == '1'


def test_webhook_and_alimtalk(mock):
    check(mock, 'lookup_reseller_webhook', lambda c: c.lookup_reseller_webhook(), 'get', 'reseller/webhook')
    check(mock, 'update_reseller_webhook', lambda c: c.update_reseller_webhook('https://h.kr/r', events=[], rotate_secret=True),
          'put', 'reseller/webhook', body={'url': 'https://h.kr/r', 'events': [], 'rotate_secret': True})
    check(mock, 'link_alimtalk_channel', lambda c: c.link_alimtalk_channel('ksp_1', ['app_1', 'app_2']),
          'post', 'reseller/alimtalk/channel/link', body={'ksp_id': 'ksp_1', 'app_ids': ['app_1', 'app_2']})


def test_destroy_provider_empty_body(mock):
    mock['next'] = _Response(content=b'', headers={})
    _, result = check(mock, 'test_destroy_provider', lambda c: c.test_destroy_provider('prov_1'),
                      'delete', 'reseller/test/seller/prov_1')
    assert result == {}


def test_path_segment(mock):
    check(mock, 'lookup_seller', lambda c: c.lookup_seller('a/b c'), 'get', 'reseller/seller/a%2Fb%20c')
    before = len(mock['calls'])
    for call in (lambda c: c.lookup_seller(''), lambda c: c.lookup_seller('   '),
                 lambda c: c.revoke_seller_app_key_chain(' ', 'app_1', 'pg'),
                 lambda c: c.update_seller_onboarding('prov_1', '\t', AGREEMENTS)):
        with pytest.raises(ValueError):
            call(mock['client'])
    assert len(mock['calls']) == before


@pytest.mark.parametrize('disposition, expected', [
    ("attachment; filename*=UTF-8'ko'%ED%95%9C%EA%B8%80.pdf", '한글.pdf'),
    ("attachment; filename*=utf-8''%ED%95%9C%EA%B8%80.pdf", '한글.pdf'),
    ('attachment; filename="fallback.pdf"; filename*=UTF-8\'en-US\'a%20b.pdf', 'a b.pdf'),
    ("attachment; filename*=ISO-8859-1'en'caf%E9.pdf", 'caf\u00e9.pdf'),
    ('attachment; filename="a;b.pdf"', 'a;b.pdf'),
    ('attachment; filename="a;b.pdf"; size=10', 'a;b.pdf'),
    ('attachment; filename=plain.pdf; size=10', 'plain.pdf'),
    ('attachment', None),
])
def test_download_filename(mock, disposition, expected):
    mock['next'] = _Response(content=b'%PDF', headers={'Content-Type': 'application/pdf', 'Content-Disposition': disposition})
    result = mock['client'].download_onboarding_document('prov_1', 'ob_1', 'business_license')
    assert result['filename'] == expected


# 메서드마다 (호출, HTTP 메서드, 경로) — 이 테스트 혼자 돌아도 34개를 모두 부른다
ALL_METHODS = {
    'create_seller': (lambda c: c.create_seller('pk_1', '상점', 'a@b.com'), 'post', 'reseller/seller'),
    'list_sellers': (lambda c: c.list_sellers(), 'get', 'reseller/seller'),
    'lookup_seller': (lambda c: c.lookup_seller('prov_1'), 'get', 'reseller/seller/prov_1'),
    'update_seller': (lambda c: c.update_seller('prov_1', zip=''), 'put', 'reseller/seller/prov_1'),
    'lookup_reseller_me': (lambda c: c.lookup_reseller_me(), 'get', 'reseller/me'),
    'list_seller_apps': (lambda c: c.list_seller_apps('prov_1'), 'get', 'reseller/seller/app'),
    'lookup_seller_app': (lambda c: c.lookup_seller_app('app_1'), 'get', 'reseller/seller/app/app_1'),
    'create_seller_app': (lambda c: c.create_seller_app('prov_1'), 'post', 'reseller/seller/app'),
    'retry_seller_app_commerce': (lambda c: c.retry_seller_app_commerce('app_1'), 'put', 'reseller/seller/app/commerce/app_1'),
    'lookup_commerce_webhook': (lambda c: c.lookup_commerce_webhook('app_1'), 'get', 'reseller/seller/app/commerce/app_1/webhook'),
    'update_commerce_webhook': (lambda c: c.update_commerce_webhook('app_1', ''), 'put', 'reseller/seller/app/commerce/app_1/webhook'),
    'list_seller_app_payment_methods': (lambda c: c.list_seller_app_payment_methods('app_1'), 'get', 'reseller/seller/app/app_1/payment-methods'),
    'list_pgs': (lambda c: c.list_pgs(), 'get', 'reseller/pgs'),
    'update_seller_app_payment_lock': (lambda c: c.update_seller_app_payment_lock('app_1', True), 'put', 'reseller/seller/app/app_1/payment-lock'),
    'lookup_reseller_billing': (lambda c: c.lookup_reseller_billing(), 'get', 'reseller/billing'),
    'list_seller_app_key_chains': (lambda c: c.list_seller_app_key_chains('app_1'), 'get', 'reseller/seller/app/key-chain/app_1'),
    'create_seller_app_key_chain': (lambda c: c.create_seller_app_key_chain('app_1', 'pg', 'k1'), 'post', 'reseller/seller/app/key-chain'),
    'revoke_seller_app_key_chain': (lambda c: c.revoke_seller_app_key_chain('kc_1', 'app_1', 'pg'), 'delete', 'reseller/seller/app/key-chain/kc_1'),
    'list_key_chain_scopes': (lambda c: c.list_key_chain_scopes('pg'), 'get', 'reseller/scopes'),
    'reissue_seller_app_keys': (lambda c: c.reissue_seller_app_keys('app_1', 'pg'), 'post', 'reseller/seller/app/keys/reissue'),
    'update_seller_payment_resources': (lambda c: c.update_seller_payment_resources('app_1', []), 'patch', 'reseller/seller/app/resource/app_1'),
    'member_invite': (lambda c: c.member_invite('app_1', 'm@b.com'), 'post', 'reseller/invite'),
    'create_onboarding_session': (lambda c: c.create_onboarding_session('prov_1', 'pg_join'), 'post', 'reseller/seller/prov_1/onboarding/session'),
    'list_seller_onboardings': (lambda c: c.list_seller_onboardings('prov_1'), 'get', 'reseller/seller/prov_1/onboarding'),
    'submit_seller_onboarding': (lambda c: c.submit_seller_onboarding('prov_1', 'nicepay', AGREEMENTS), 'post', 'reseller/seller/prov_1/onboarding'),
    'update_seller_onboarding': (lambda c: c.update_seller_onboarding('prov_1', 'ob_1', AGREEMENTS), 'put', 'reseller/seller/prov_1/onboarding/ob_1'),
    'create_seller_file_grant': (lambda c: c.create_seller_file_grant('prov_1', 'business_license'), 'post', 'reseller/seller/prov_1/files/grant'),
    'list_agreements': (lambda c: c.list_agreements(), 'get', 'reseller/agreements'),
    'list_onboarding_documents': (lambda c: c.list_onboarding_documents('prov_1', 'ob_1'), 'get', 'reseller/seller/prov_1/onboarding/ob_1/documents'),
    'download_onboarding_document': (lambda c: c.download_onboarding_document('prov_1', 'ob_1', 'business_license'),
                                     'get', 'reseller/seller/prov_1/onboarding/ob_1/documents/business_license'),
    'lookup_reseller_webhook': (lambda c: c.lookup_reseller_webhook(), 'get', 'reseller/webhook'),
    'update_reseller_webhook': (lambda c: c.update_reseller_webhook(''), 'put', 'reseller/webhook'),
    'link_alimtalk_channel': (lambda c: c.link_alimtalk_channel('ksp_1', ['app_1']), 'post', 'reseller/alimtalk/channel/link'),
    'test_destroy_provider': (lambda c: c.test_destroy_provider('prov_1'), 'delete', 'reseller/test/seller/prov_1'),
}


def test_all_34_methods_covered(mock):
    from bootpay_backend.reseller import BootpayResellerMixin
    public = {name for name in dir(BootpayResellerMixin) if not name.startswith('_')}
    assert len(public) == 34
    assert set(ALL_METHODS) == public
    for name, (call, method, path) in ALL_METHODS.items():
        before = len(mock['calls'])
        call(mock['client'])
        assert len(mock['calls']) == before + 1, f'{name}: 요청 1건'
        req = mock['calls'][-1]
        assert (req['method'], req['url']) == (method, BASE + path), name
